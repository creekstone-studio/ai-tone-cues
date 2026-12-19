# ai-tone-cues — find the evidence behind an "AI-sounding" verdict

> Show **why** a text sounds AI-written — with countable, appealable cues. Never rewrites, never labels the author.

**Every other tool helps you "remove AI tone". This one shows you the evidence behind the verdict.**

Told "this reads AI-ish" but not which sentence or phrase triggered it? A reviewer gives a verdict without evidence, so you cannot appeal? `ai-tone-cues` breaks "AI tone" into a **countable, appealable list of cues** — each hit comes with the matched snippet, the original sentence, its exact position, and a rebuttal note you can use.

**It flags evidence only — never labels authorship, never rewrites, never gives an AI score.**

## When to use

- Your draft was flagged "AI-ish" and you want to know **which sentences and which patterns** triggered it
- You need an **appealable list of cues** for review, with every item rebuttable
- Before de-AI-ing a text, see the **cues** first and decide what to change

## Install

```bash
npx skills add creekstone-studio/ai-tone-cues
```

## Six cue types

| Cue | Examples |
|---|---|
| three-part parallelism | "not only… but also… even more" |
| dash density | "This tech — disrupts tradition — reshapes the field" |
| vague attribution | "studies show / data shows / experts say" |
| promotional adjectives | "revolutionary / empowers / industry-leading" |
| abstract-noun stacking | "dimension / ecosystem / closed loop / lever" |
| filler endings | "in conclusion, it is of great significance" |

## Usage

```bash
# 1. Put your text in JSONL, one segment per line
echo '{"id": "A1", "text": "This not only improves efficiency but also cuts cost."}' > draft.jsonl

# 2. Run the annotator
python3 scripts/annotate.py --input draft.jsonl --output cues.md --format md

# Output language follows the input (CJK -> Chinese, otherwise English); override with --lang zh|en

# 3. Self-test
python3 scripts/annotate.py --self-test
```

Each hit returns: cue name, matched snippet, original sentence, start position, and a rebuttal note for the author.

## Why "flag-only"

A cue hit means "worth a look", not "guilty". Humans use tri-part parallelism and dashes too; promotional words can be accurate domain terms. This skill puts **judgment back in human hands** — the tool lists evidence, people decide.

## Background

The cue table comes from a reverse-lookup of the "remove AI tone" tool ecosystem: rewriting is a red ocean (plenty of "one-click de-AI" tools), while "show me why it was flagged" is almost empty. This skill takes the inverted angle on humanizer methodology.

## License

MIT
