#!/usr/bin/env python3
"""AI-tone cue annotator: flags countable, explainable surface cues in a text.

Red lines (enforced in code):
- No authorship verdict: never outputs "AI-written / human-written / AI rate XX%"
- Never rewrites: original sentences are copied verbatim; only cue snippet + position are marked
- No network, no API
- Never fabricates a hit: every hit is a substring of the input text
- No overclaiming: banned verdict phrases are blocked statically

Input:  JSONL, one segment per line: {"id": "A1", "text": "..."}
Output: an appealable Markdown or CSV list. Each hit = cue name + matched snippet
        + original sentence + position + author rebuttal note.

Language: pass --lang zh|en|auto (default auto = zh if the input contains CJK
characters, otherwise en). Chinese and English cue patterns are both applied.
"""
import argparse
import csv
import io
import json
import pathlib
import re
import sys

DISCLAIMER = {
    "zh": ("本清单只列可数的表层判据及其命中位置，不判定文字是否由 AI 生成，"
           "也不给出「AI 率」。判据命中不等于结论——作者可逐条反驳，审稿人须自行复核。"),
    "en": ("This list shows countable surface cues and their positions only. It does not "
           "decide whether the text was AI-generated and gives no AI score. A cue hit is "
           "not a conclusion — authors may rebut each item; reviewers verify each item."),
}

# Over-claiming phrases: presence means the red line was crossed.
BANNED = re.compile(
    r"(?:判定为\s*AI|确认为\s*AI|确定为\s*AI|这是\s*AI\s*写|AI\s*生成率|AI\s*率\s*\d|"
    r"非\s*AI\s*生成|确定是人写|AI\s*含量|必然是\s*AI|一定是\s*AI|"
    r"confirmed\s+(?:as\s+)?AI|definitely\s+(?:AI|human)[- ](?:written|generated)|"
    r"ai\s+probability\s+(?:is|of)|AI\s+detection\s+score)",
    re.I,
)

# Each rule: key, zh name, en name, regex (covers both languages), zh rebuttal, en rebuttal.
RULES = [
    ("parallelism", "三段式排比", "three-part parallelism",
     re.compile(
         r"(?:不仅.{1,30}?而且.{1,30}?更|首先.{1,40}?其次.{1,40}?最后|"
         r"一方面.{1,40}?另一方面.{1,40}?同时|"
         r"not only[^\n]{1,80}?but (?:also )?[^\n]{1,60}|"
         r"first(?:ly)?[^\n]{1,40}?,\s*second(?:ly)?[^\n]{1,40}?,\s*(?:and )?finally)",
         re.I),
     "人写也常用三段式；若这是有意修辞，请说明表达意图",
     "Humans use triads too; if this is deliberate rhetoric, explain the intent"),
    ("dashes", "破折号堆叠", "dash density",
     re.compile(r"(?:——[^。！？\n]{1,80}){2,}|(?:—[^。！？.!?\n]{1,80}){2,}"),
     "破折号密度受编辑习惯影响；请说明是否为个人文风",
     "Dash density is a style habit; explain whether it is your own voice"),
    ("vague", "模糊归因", "vague attribution",
     re.compile(
         r"(?:研究表明|数据显示|调查显示|专家(?:称|指出|认为)|有研究|有数据|"
         r"众所周知|普遍认为|据统计|相关资料|据悉|有人说|"
         r"(?:studies|research|data|surveys?|experts?)\s+(?:show|shows|suggest|suggests|"
         r"say|says|indicate|indicates|confirm|confirms)|"
         r"it is (?:widely )?(?:said|known|believed)|"
         r"according to (?:experts|research|studies|data)|"
         r"many (?:experts|people) (?:believe|say))",
         re.I),
     "补上具体研究标题与发布方即可申诉；没有主体确实应改",
     "Name the study or source to rebut; no source at all should be fixed"),
    ("promo", "宣传性形容词", "promotional adjectives",
     re.compile(
         r"(?:革命性|颠覆性|颠覆传统|开创性|开创未来|重塑格局|划时代|赋能|深度融合|全面提升|"
         r"极致体验|卓越|行业领先|领先水平|生态闭环|重磅|绝佳|完美|"
         r"revolutionary|game[- ]changing|groundbreaking|cutting[- ]edge|"
         r"industry[- ]leading|world[- ]class|transformative|unprecedented|seamless(?:ly)?|"
         r"state[- ]of[- ]the[- ]art|best[- ]in[- ]class|next[- ]generation|pioneering|"
         r"empower(?:s|ed|ing)?)",
         re.I),
     "行业术语或真实评价不算 AI 味；请给出依据或换中性表述",
     "Domain terms or honest praise are not AI tone; cite evidence or use neutral wording"),
    ("abstraction", "抽象名词堆砌", "abstract-noun stacking",
     re.compile(
         r"(?:维度|生态|闭环|抓手|范式|底层逻辑|方法论|价值链|顶层设计)"
         r"[，、/].{0,20}(?:维度|生态|闭环|抓手|范式|底层逻辑|方法论|价值链|顶层设计)|"
         r"(?:dimension|ecosystem|closed[- ]loop|synerg(?:y|ies)|paradigm|holistic|"
         r"leverage|framework|methodology|value chain|top[- ]level design)"
         r".{0,20}?(?:,|/|and)\s*"
         r"(?:dimension|ecosystem|closed[- ]loop|synerg(?:y|ies)|paradigm|holistic|"
         r"leverage|framework|methodology|value chain|top[- ]level design)",
         re.I),
     "抽象词连用可读但空洞；请补具体事例或删去冗余",
     "Stacked abstractions read as empty; add a concrete example or cut the redundancy"),
]

# Empty wrap-ups: a separate rule.
FILLER = re.compile(
    r"(?:总之|综上所述|总而言之)[^。\n]{0,80}(?:值得|重要|意义|启示|需(?:要)?(?:注意|关注))|"
    r"(?:in conclusion|to sum up|in summary|all in all|ultimately)[^.!?\n]{0,100}?"
    r"(?:worth (?:noting|attention|exploring)|of (?:great |significant |vital )?significance|"
    r"it is (?:important|worth|clear) (?:to note|noting)?|"
    r"plays? a (?:key|crucial|vital|pivotal) role)",
    re.I,
)
FILLER_NAMES = {"zh": "空泛结尾", "en": "filler endings"}
FILLER_REBUT = {
    "zh": "若结尾确有信息量，请改写为具体结论而非套话",
    "en": "If the ending carries real information, write a concrete conclusion instead",
}


def find_evidence(text, lang="zh"):
    """Return [(cue name, matched snippet, rebuttal note)] — snippets are substrings of text."""
    out = []
    seen = set()
    for _key, name_zh, name_en, pat, rebut_zh, rebut_en in RULES:
        name = name_en if lang == "en" else name_zh
        rebut = rebut_en if lang == "en" else rebut_zh
        for m in pat.finditer(text):
            frag = m.group(0).strip()
            k = (name, frag)
            if frag and k not in seen:
                seen.add(k)
                out.append((name, frag, rebut))
    for m in FILLER.finditer(text):
        frag = m.group(0).strip()
        k = (FILLER_NAMES[lang], frag)
        if frag and k not in seen:
            seen.add(k)
            out.append((FILLER_NAMES[lang], frag, FILLER_REBUT[lang]))
    return out


def read_records(path):
    p = pathlib.Path(path)
    if not p.is_file():
        raise ValueError("Input file not found: " + str(p))
    out = []
    for lineno, raw in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            rec = json.loads(raw)
        except json.JSONDecodeError as e:
            raise ValueError("Line %d is not valid JSON: %s" % (lineno, e))
        if "id" not in rec or "text" not in rec:
            raise ValueError("Line %d is missing id or text" % lineno)
        out.append((str(rec["id"]), str(rec["text"])))
    return out


def detect_lang(records):
    joined = "\n".join(t for _, t in records)
    return "zh" if re.search(r"[\u4e00-\u9fff]", joined) else "en"


def build(records, lang="zh"):
    """Return (rows, counts). row = (segment id, line no, cue, snippet, position, sentence, rebuttal)."""
    rows = []
    for rid, text in records:
        for lineno, line in enumerate(text.splitlines(), 1):
            if not line.strip():
                continue
            for name, frag, rebut in find_evidence(line, lang):
                pos = line.find(frag)
                rows.append((rid, lineno, name, frag, pos, line.strip(), rebut))
    counts = {}
    for r in rows:
        counts[r[2]] = counts.get(r[2], 0) + 1
    return rows, counts


def render_md(rows, counts, lang="zh"):
    o = io.StringIO()
    if lang == "en":
        o.write("# AI Tone Cues · Appealable List\n\n")
        o.write(DISCLAIMER["en"] + "\n\n")
        if not rows:
            o.write("No countable cue was hit in this text. That does not prove the text is "
                    "clean — it only means no surface signal fired. Read it yourself.\n")
            return o.getvalue()
        o.write("Hit summary: " + " / ".join("%s %d" % (k, v) for k, v in sorted(counts.items())) +
                " — %d total.\n\n" % len(rows))
        for i, (rid, lineno, name, frag, pos, line, rebut) in enumerate(rows, 1):
            o.write("## %d. [%s] %s line %d · char %d\n\n" % (i, name, rid, lineno, pos))
            o.write("- Matched snippet: `%s`\n" % frag)
            o.write("- Original sentence: %s\n" % line)
            o.write("- Author rebuttal: %s\n\n" % rebut)
        o.write("---\n\n" + DISCLAIMER["en"] + "\n")
        return o.getvalue()
    o.write("# AI 味判据 · 可申诉清单\n\n")
    o.write(DISCLAIMER["zh"] + "\n\n")
    if not rows:
        o.write("本批文本没有命中任何可数判据。这不等于「没有人味问题」，"
                "只说明表观信号未触发，请人工通读。\n")
        return o.getvalue()
    o.write("命中汇总：" + " / ".join("%s %d 条" % (k, v) for k, v in sorted(counts.items())) +
            "，合计 %d 条。\n\n" % len(rows))
    for i, (rid, lineno, name, frag, pos, line, rebut) in enumerate(rows, 1):
        o.write("## %d. [%s] %s 第 %d 行 · 第 %d 字\n\n" % (i, name, rid, lineno, pos))
        o.write("- 命中片段：`%s`\n" % frag)
        o.write("- 原句：%s\n" % line)
        o.write("- 作者可申诉：%s\n\n" % rebut)
    o.write("---\n\n" + DISCLAIMER["zh"] + "\n")
    return o.getvalue()


def render_csv(rows, lang="zh"):
    o = io.StringIO()
    w = csv.writer(o)
    if lang == "en":
        w.writerow(["#", "Cue", "Segment", "Line", "Start", "Snippet", "Sentence", "Author rebuttal"])
    else:
        w.writerow(["序号", "判据", "段id", "行号", "起始字位", "命中片段", "原句", "作者可申诉"])
    for i, (rid, lineno, name, frag, pos, line, rebut) in enumerate(rows, 1):
        w.writerow([i, name, rid, lineno, pos, frag, line, rebut])
    return o.getvalue()


def check_redline(text):
    m = BANNED.search(text)
    return None if not m else "verdict phrasing found: " + m.group(0)


def self_test():
    zh_cases = [
        ("这不仅提升了效率，而且降低了成本，更改变了整个行业。", {"三段式排比"}, "三段式"),
        ("这项技术——颠覆传统——重塑格局——开创未来。", {"破折号堆叠", "宣传性形容词"}, "破折号+宣传词"),
        ("研究表明，这一比例高达80%。", {"模糊归因"}, "模糊归因"),
        ("我们在维度、生态、闭环上做了顶层设计。", {"抽象名词堆砌"}, "抽象名词堆砌"),
        ("综上所述，这一发现具有重要意义，值得关注。", {"空泛结尾"}, "空泛结尾"),
        ("今天下午三点开会，请带上周的报表。", set(), "无判据→不产出"),
    ]
    en_cases = [
        ("This not only improves efficiency but also cuts cost and even reshapes the industry.",
         {"three-part parallelism"}, "parallelism"),
        ("This tech — disrupts tradition — reshapes the field.", {"dash density"}, "dashes"),
        ("Studies show that this approach works.", {"vague attribution"}, "vague attribution"),
        ("A revolutionary, game-changing platform.", {"promotional adjectives"}, "promo"),
        ("In conclusion, the findings are of great significance and worth noting.",
         {"filler endings"}, "filler"),
        ("We meet at 3 pm to review last week's report.", set(), "no cue"),
    ]
    fail = []
    for text, expect, label in zh_cases:
        got = {n for n, _, _ in find_evidence(text, "zh")}
        if not expect and got:
            fail.append("false hit: %s -> %s" % (label, got))
        if expect and not expect.issubset(got):
            fail.append("missed: %s expect %s got %s" % (label, expect, got))
    for text, expect, label in en_cases:
        got = {n for n, _, _ in find_evidence(text, "en")}
        if not expect and got:
            fail.append("false hit: %s -> %s" % (label, got))
        if expect and not expect.issubset(got):
            fail.append("missed: %s expect %s got %s" % (label, expect, got))
    zh_records = [
        ("A1", "这不仅提升了效率，而且降低了成本，更改变了整个行业。"),
        ("A2", "研究表明，这一比例高达80%。\n今天下午三点开会，请带上周的报表。"),
        ("A3", "我们在维度、生态、闭环上做了顶层设计。\n综上所述，这一发现具有重要意义。"),
    ]
    en_records = [
        ("E1", "This not only improves efficiency but also cuts cost, and even reshapes the industry."),
        ("E2", "Studies show that this works.\nWe meet at 3 pm to review last week's report."),
        ("E3", "This tech — disrupts tradition — reshapes the field.\nIn conclusion, it is of great significance."),
    ]
    rows_zh, c_zh = build(zh_records, "zh")
    rows_en, c_en = build(en_records, "en")
    if len(rows_zh) < 4:
        fail.append("zh end-to-end too few rows: %d" % len(rows_zh))
    if len(rows_en) < 4:
        fail.append("en end-to-end too few rows: %d" % len(rows_en))
    md_zh = render_md(rows_zh, c_zh, "zh")
    md_en = render_md(rows_en, c_en, "en")
    for md, lang in ((md_zh, "zh"), (md_en, "en")):
        bad = check_redline(md)
        if bad:
            fail.append(bad)
        if DISCLAIMER[lang] not in md:
            fail.append("missing disclaimer " + lang)
    if re.search(r"[\u4e00-\u9fff]", md_en):
        fail.append("en output contains CJK characters")
    if "作者可申诉" not in md_zh:
        fail.append("zh missing rebuttal hint")
    if "Author rebuttal" not in md_en:
        fail.append("en missing rebuttal hint")
    if "作者可申诉" not in render_csv(rows_zh, "zh") or "起始字位" not in render_csv(rows_zh, "zh"):
        fail.append("zh CSV missing columns")
    if "Author rebuttal" not in render_csv(rows_en, "en") or "Start" not in render_csv(rows_en, "en"):
        fail.append("en CSV missing columns")
    if detect_lang(zh_records) != "zh" or detect_lang(en_records) != "en":
        fail.append("auto language detection failed")
    print("[self-test] cue cases %d zh + %d en / end-to-end %d + %d segments / rows %d + %d"
          % (len(zh_cases), len(en_cases), len(zh_records), len(en_records), len(rows_zh), len(rows_en)))
    if fail:
        for f in fail:
            print("  FAIL " + f)
        return 1
    print("[self-test] PASS %d/%d" % (len(zh_cases) + len(en_cases), len(zh_cases) + len(en_cases)))
    return 0


def main():
    ap = argparse.ArgumentParser(
        description="AI tone evidence annotator: flags countable cues only; no authorship verdict, never rewrites")
    ap.add_argument("--input", help="input JSONL file")
    ap.add_argument("--output", help="output .md or .csv")
    ap.add_argument("--format", choices=("md", "csv"), default="md")
    ap.add_argument("--lang", choices=("auto", "zh", "en"), default="auto",
                    help="output language; auto = zh if the input contains CJK characters, else en")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.input:
        ap.error("need --input or --self-test")
    records = read_records(args.input)
    lang = args.lang if args.lang in ("zh", "en") else detect_lang(records)
    rows, counts = build(records, lang)
    fmt = args.format
    if args.output and args.output.lower().endswith(".csv"):
        fmt = "csv"
    text = render_csv(rows, lang) if fmt == "csv" else render_md(rows, counts, lang)
    bad = check_redline(text)
    if bad:
        print("red line failed: " + bad, file=sys.stderr)
        return 2
    if args.output:
        pathlib.Path(args.output).write_text(text, encoding="utf-8")
        print("wrote %s: %d cue hits (%s)" % (args.output, len(rows), counts))
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
