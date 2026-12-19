# AI tone cue rules and false-positive boundaries

## A cue is not a verdict

All six cues are **countable surface features** a machine can detect reliably, and none of them
alone proves authorship. A cue hit means "this sentence deserves a second look", not "this was
written by AI". Every item in the output carries an "Author rebuttal" note so that defending
against a flag is as easy as raising one.

## The six cues in detail

1. **Three-part parallelism**: "not only… but also… even more", "first… second… finally",
   "on the one hand… on the other hand… at the same time". Humans write this way too; a hit only
   says the cadence is tidy — check whether the content is empty.
2. **Dash density**: two or more em-dash asides in one sentence. Some authors write this way;
   after a hit, look at whether the asides carry substance.
3. **Vague attribution**: studies show / data shows / experts say / it is well known / statistics
   show — with no named source. These are the ones most worth fixing: not because they sound like
   AI, but because nobody can check them. Name the study title and publisher and the flag is rebutted.
4. **Promotional adjectives**: revolutionary / game-changing / groundbreaking / pioneering /
   reshaping the industry / empowering / deeply integrated / fully upgraded / industry-leading /
   closed-loop ecosystem / blockbuster / stellar / perfect. Industry terms or honest praise do not
   count; cite evidence or use neutral wording.
5. **Abstract-noun stacking**: two or more of dimension / ecosystem / closed loop / lever /
   paradigm / underlying logic / methodology / value chain / top-level design used together.
   Add a concrete example or cut the redundancy.
6. **Filler endings**: in conclusion / in summary + of great significance / worth noting /
   lessons learned. Replace with a concrete conclusion.

The same rules apply to Chinese text with the corresponding Chinese cue words.

## Boundaries written into the output

- The tool does not judge authenticity or authorship and does not compute an AI score.
- Many hits ≠ AI-written; few hits ≠ human-written.
- Every cue includes an "Author rebuttal" note; the author's line-by-line rebuttal outranks the
  tool's output.

## Division of labour with rewriting tools

De-AI rewriting tools (edit) and this tool (flag) are two separate steps: first get the cue list
here, let the author rebut or revise, then decide whether a rewriting tool is needed. This tool
never enters the rewriting step.
