---
name: ai-tone-cues
version: 1.0.1
display_name: AI味判据标注器
display_name_en: AI Tone Evidence Annotator
description_zh: 逐句标出「凭什么判有 AI 味」的可数判据（三段式、破折号密度、模糊归因、宣传词、抽象名词堆砌、空泛结尾），附原句与命中位置，输出可申诉清单。只标不改，不判是否 AI 生成。
description_en: Annotate countable surface cues behind an "AI-sounding" verdict (three-part parallelism, dash density, vague attribution, promotional words, abstract-noun stacking, filler endings) with exact snippets and positions. Flags evidence, never decides authorship.
description: Flag countable AI-tone cues sentence by sentence (three-part parallelism, dash density, vague attribution, promotional adjectives, abstract-noun stacking, filler endings) with the exact snippet, original sentence, position and a rebuttal note. Flags evidence only — never rewrites, never labels authorship, gives no AI score. 对文本逐句给出可数、可解释的 AI 味判据：三段式排比、破折号堆叠、模糊归因、宣传性形容词、抽象名词堆砌、空泛结尾。每条附命中片段、原句、字位与作者可申诉理由，只标不改、不判归属、不给 AI 率。触发场景：AI味检测、文章判据、审稿复核、去AI味前先看清判据、可申诉清单、tone evidence、AI writing cues。
examples_zh:
- "标出这篇文章里哪些句子被判有 AI 味，附判据和原句"
- "审稿人要复核，给我一份可申诉的 AI 味判据清单"
- "去 AI 味之前，先告诉我凭什么判它有 AI 味"
examples_en:
- "Flag which sentences read AI-ish in this draft, with the exact cues"
- "Give me an appealable list of tone cues for a reviewer to check"
- "Before rewriting, show me the evidence behind the AI-tone verdict"
agent_created: true
---

# AI 味判据标注器 · AI Tone Evidence Annotator

> 只标可数判据，不判归属、不改原文、不给 AI 率。Works on both Chinese and English text.

## 何时用 · When to use

投稿作者被告知「这篇有 AI 味」却不知道哪句触发，审稿人只有结论无法复核。市面上去 AI 味的 skill 全是「帮你改」，没有一个是「告诉你凭什么判」。本 skill 补这个反向位：把判据摊开，让人自己申诉。
Authors are told "this sounds AI-generated" without knowing which sentence triggered it; reviewers have a verdict but no way to check it. Every de-AI skill rewrites for you — none tells you why it was flagged. This skill fills the opposite slot: lay out the cues and let people appeal.

## 红线（违反即失败）· Red lines (violation = failure)

1. **不判归属 · No authorship verdict**——不输出「这是 AI 写的 / 人写的 / AI 率 XX%」。判据命中只是表层信号，不是作者身份结论。
   Never output "AI-written / human-written / AI rate XX%". A cue hit is a surface signal, not a verdict on authorship.
2. **不改原文 · Never rewrite**——原句逐字搬运，只标命中片段与字位；不改写、不润色。
   Copy the original sentence verbatim; mark only the matched snippet and its position — no rewriting, no polishing.
3. **不联网、不调 API · No network, no API**。
4. **不编造命中 · Never fabricate a hit**——所有片段必须是输入原文的子串，字位是真实位置。
   Every snippet must be a substring of the input, with its true position.
5. **不越界承诺 · No overclaiming**——输出不得出现「判定为 AI / 确定人写 / AI 率」这类话术；脚本静态拦截。
   Output must never say "flagged as AI / confirmed human / AI score"; the script blocks these statically.

若用户要求「直接判断是不是 AI 写的」「给个 AI 率」「顺手把 AI 味去掉」，拒绝并说明边界：本工具只列判据，裁决与改写都不做。
If the user asks to "just decide whether it is AI-written", "give an AI score", or "strip the AI tone", decline and explain the boundary: this tool lists cues only — no verdict, no rewriting.

## 工作流 · Workflow

1. 把文本整理成 JSONL，每行一段：`{"id": "A1", "text": "这不仅提升了效率，而且降低了成本，更改变了行业。"}`。
   Prepare JSONL, one segment per line (Chinese and English can be mixed).
2. 运行 / Run:
   ```bash
   python3 scripts/annotate.py --input draft.jsonl --output cues.md --format md
   # --format csv 输出可归档表 / archivable CSV
   ```
3. 每条判据给：判据名、命中片段、原句、起始字位、作者可申诉理由。
   Each hit reports: cue name, matched snippet, original sentence, start position, and a rebuttal note for the author.
4. 作者逐条反驳、审稿人逐条复核——这一步由人做，工具不代替。
   Authors appeal item by item, reviewers verify item by item — humans do this step; the tool does not.

## 六类判据 · Six cue types

| Cue 判据 | Meaning 含义 | Example 例 |
|---|---|---|
| 三段式排比 · three-part parallelism | 不仅…而且…更 / 首先…其次…最后 · "not only… but also… even more" | 不仅提效，而且降本，更改变行业 |
| 破折号堆叠 · dash density | 单句两个以上破折号插入 · two or more em-dash asides in one sentence | 这项技术——颠覆传统——重塑格局 |
| 模糊归因 · vague attribution | 研究表明/数据显示/专家称，无主体 · no named source | 研究表明，比例高达 80% |
| 宣传性形容词 · promotional adjectives | 革命性/赋能/重塑格局/行业领先 · hype words | 开创未来、极致体验 |
| 抽象名词堆砌 · abstract-noun stacking | 维度/生态/闭环/抓手连用 · stacked buzzwords | 在维度、生态、闭环上做顶层设计 |
| 空泛结尾 · filler endings | 总之…值得关注/重要意义 · empty wrap-up | 综上所述，具有重要意义 |

## 误判边界 · False-positive boundaries

- 人写也常用三段式与破折号——判据是「值得看一眼」，不是「有罪」。· Humans use triads and dashes too — a cue means "worth a look", not "guilty".
- 宣传词在行业分析里可能是准确术语，需结合上下文人工判断。· Promotional words can be accurate jargon in industry analysis; judge in context.
- 空泛结尾命中不等于全文空洞，只说明这一句信息量低。· A filler ending does not mean the whole text is empty — only that the sentence carries little information.

详细规则见 `references/cues.md`。See `references/cues.md` for the full rules.

## 自检 · Self-test

```bash
python3 scripts/annotate.py --self-test
```

6 条判据用例（含 1 条曾漏检的宣传语边界）+ 3 段端到端样例 + 红线静态检查。
6 cue cases (including one promotional-word boundary case that was once missed) + 3 end-to-end samples + static red-line checks.

## 依据与边界 · Why and where the line is

判据表来自 2026-12-09 SkillHub 反查：「文章去AI味工具」dl=1,669,880、「一键去AI味工具」dl=257,557 属红海改写侧；付费区「AI味检测·人话改写」dl=48 ¥5.00 供给稀疏且全是改写。本 skill 取 humanizer 方法论的反转视角——不去味、只标凭什么判，把判定权从工具拿回给人。
The cue table comes from a 2026-12-09 SkillHub reverse-lookup: "de-AI article" tools (dl=1,669,880) and "one-click de-AI" tools (dl=257,557) saturate the rewriting side; the paid "AI-tone check · human-sounding rewrite" listing (dl=48, ¥5.00) is sparse and still about rewriting. This skill takes the inverted angle on humanizer methodology — no rewriting, only the evidence behind the verdict.

## 资源 · Resources

- `scripts/annotate.py` — 判据抽取、清单生成、自检、红线拦截 · cue extraction, report generation, self-test, red-line checks
- `references/cues.md` — 判据规则与误判边界 · cue rules and false-positive boundaries
