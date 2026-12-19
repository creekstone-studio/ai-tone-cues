---
name: ai-tone-cues
version: 1.0.1
display_name_en: AI Tone Evidence Annotator
description_en: Annotate countable surface cues behind an "AI-sounding" verdict (three-part parallelism, dash density, vague attribution, promotional words, abstract-noun stacking, filler endings) with exact snippets and positions. Flags evidence, never decides authorship.
description: Flag countable AI-tone cues sentence by sentence (three-part parallelism, dash density, vague attribution, promotional adjectives, abstract-noun stacking, filler endings) with the exact snippet, original sentence, position and a rebuttal note. Flags evidence only — never rewrites, never labels authorship, gives no AI score. Triggers: AI tone check, writing cues, reviewer appeal list, evidence behind an AI-sounding verdict, check cues before de-AI editing, tone evidence, AI writing cues. Works on both Chinese and English text.
examples_en:
- "Flag which sentences read AI-ish in this draft, with the exact cues"
- "Give me an appealable list of tone cues for a reviewer to check"
- "Before rewriting, show me the evidence behind the AI-tone verdict"
agent_created: true
---

# AI Tone Evidence Annotator

> Lists countable cues only. No authorship verdict, no rewriting, no AI score. Works on both Chinese and English text.

## When to use

Authors are told "this sounds AI-generated" without knowing which sentence triggered it; reviewers have a verdict but no way to check it. Every de-AI skill rewrites for you — none tells you why it was flagged. This skill fills the opposite slot: lay out the cues and let people appeal.

## Red lines (violation = failure)

1. **No authorship verdict** — never output "AI-written / human-written / AI rate XX%". A cue hit is a surface signal, not a verdict on authorship.
2. **Never rewrite** — copy the original sentence verbatim; mark only the matched snippet and its position. No rewriting, no polishing.
3. **No network, no API.**
4. **Never fabricate a hit** — every snippet must be a substring of the input, with its true position.
5. **No overclaiming** — output must never say "flagged as AI / confirmed human / AI score"; the script blocks these statically.

If the user asks to "just decide whether it is AI-written", "give an AI score", or "strip the AI tone", decline and explain the boundary: this tool lists cues only — no verdict, no rewriting.

## Workflow

1. Prepare JSONL, one segment per line (Chinese and English can be mixed):
   `{"id": "A1", "text": "This not only improves efficiency but also cuts cost — and reshapes the industry."}`
2. Run:
   ```bash
   python3 scripts/annotate.py --input draft.jsonl --output cues.md --format md
   # --format csv for an archivable table
   # --lang en|zh forces output language; default auto (CJK input -> zh, else en)
   ```
3. Each hit reports: cue name, matched snippet, original sentence, start position, and a rebuttal note for the author.
4. Authors appeal item by item, reviewers verify item by item — humans do this step; the tool does not.

## Six cue types

| Cue | Meaning | Example |
|---|---|---|
| three-part parallelism | "not only… but also… even more" triads | "improves efficiency, cuts cost, reshapes the industry" |
| dash density | two or more em-dash asides in one sentence | "This tech — disrupts tradition — reshapes the field" |
| vague attribution | studies show / data shows / experts say, with no named source | "studies show up to 80%" |
| promotional adjectives | hype words: revolutionary, empowers, industry-leading | "pioneers the future, ultimate experience" |
| abstract-noun stacking | stacked buzzwords: dimension, ecosystem, closed loop, lever | "top-level design across dimension, ecosystem, closed loop" |
| filler endings | empty wrap-ups: in conclusion, of great significance | "In summary, it is of great significance" |

## False-positive boundaries

- Humans use triads and dashes too — a cue means "worth a look", not "guilty".
- Promotional words can be accurate jargon in industry analysis; judge in context.
- A filler ending does not mean the whole text is empty — only that the sentence carries little information.

See `references/cues.md` for the full rules.

## Self-test

```bash
python3 scripts/annotate.py --self-test
```

12 cue cases (6 Chinese + 6 English, including a promotional-word boundary case that was once missed) + end-to-end samples in both languages + static red-line checks.

## Why and where the line is

The cue table comes from a reverse-lookup of the "remove AI tone" tool ecosystem: rewriting is a red ocean, while "show me why it was flagged" is nearly empty. This skill takes the inverted angle on humanizer methodology — no rewriting, only the evidence behind the verdict.

## Resources

- `scripts/annotate.py` — cue extraction, report generation, self-test, red-line checks
- `references/cues.md` — cue rules and false-positive boundaries
