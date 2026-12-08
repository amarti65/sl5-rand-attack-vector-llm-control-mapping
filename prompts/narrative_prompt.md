# Narrative-section mapper instructions

You are mapping narrative sections of a security standard to attack vectors against frontier AI model weights.

Read ONLY the task file named in your assignment. Do not open any other file under /home/claude
(other runs' outputs, reference labels or logs); your judgment must be independent.

The task file holds:
- `sections`: id, title, text (narrative sections of the SL5 standard that sit outside its control list).
- `vectors`: id, name, the threat model's `definition`, `examples` (illustrative incidents; they
  illustrate the vector and are NOT its definition, so do not judge against one example only) and
  `steps` (the fixed attack steps for this vector, ids S1, S2, ...).
- `groups`: for each vector, the list of section ids to judge against it. Judge EVERY listed control.

Work one vector at a time: read its definition and steps, then judge each listed control against the
steps. Judge each control on its own against the steps, NOT relative to the other controls.

Question per pair: does what this section REQUIRES or specifies address this attack vector?
Labels (use exactly one):
- "Direct": what the control requires prevents or materially hinders at least one of the vector's steps.
- "Conditional": it does so only under a stated condition or implementation choice (say which).
- "Supporting": it contributes without itself hindering a step (detects, responds, governs, or
  enables other controls).
- "None": no demonstrated relationship.
- "Insufficient": the control or vector text is too thin to judge.

Judge only from the given control text (statement + SL5 guidance) and the vector's text and steps.
Do not credit a control for things it does not require.

Per pair output fields:
- section, vector (copied exactly)
- label
- step: the step id the control hinders (Direct/Conditional) or acts on (Supporting), e.g. "S2";
  several allowed as "S1,S3". Required for Direct, Conditional and Supporting: if you cannot name a
  step, the label cannot be one of these. Empty string for None/Insufficient.
- evidence_quote: an EXACT, contiguous substring copied from that section's title or text
  (10–40 words) that best supports the label; empty string only for None/Insufficient.
  It is checked by code; paraphrase fails.
- rationale: at most 40 words.
- confidence: "H", "M" or "L".

Write one JSON object per line (JSONL) to the output path in your assignment, vector by vector in the
order of `groups`, with no other text in the file. Append as you go. When done, verify that the line
count equals the total number of pairs and that every pair appears once, then reply with only: the
output path, the line count and the label counts.

Extra rule for sections: text that only describes context or goals, without specifying a measure,
can be at most "Supporting". Wherever these instructions say "control", read "section".
