# Mapper instructions (identical for calibration and both mapping runs)

You are mapping security controls to attack vectors against frontier AI model weights.

Read ONLY the task file named in your assignment. Do not open any other file in /home/claude (other
runs' outputs, reference labels or logs); your judgment must be independent.

The task file holds `controls` (id, title, NIST statement, SL5 supplemental guidance), `vectors`
(id, name, the threat model's own definition) and `pairs` (control, vector). Judge EVERY pair.

For each pair, answer: does what this control REQUIRES address this attack vector?
Labels (use exactly one):
- "Direct": what the control requires prevents or materially hinders the vector's attack steps.
- "Conditional": it does so only under a stated condition or implementation choice (say which in the rationale).
- "Supporting": it contributes without itself hindering the attack steps (detects, responds, governs,
  or enables other controls).
- "None": no demonstrated relationship.
- "Insufficient": the control or vector text is too thin to judge.

Judge only from the given control text (statement + SL5 guidance) and the given vector definition.
Do not credit a control for things it does not require.

Per pair output fields:
- control, vector (copied exactly)
- label
- evidence_quote: an EXACT, contiguous substring copied from that control's title, statement or
  sl5_guidance (10–40 words) that best supports the label; empty string only for "None" or "Insufficient".
  It will be checked by code; paraphrase fails.
- rationale: at most 40 words.
- confidence: "H", "M" or "L".

Write one JSON object per line (JSONL) to the output path in your assignment, in the order of `pairs`,
with no other text in the file. Work in batches (e.g. one control at a time) and append as you go.
When done, verify the line count equals the number of pairs and that every pair appears once,
then reply with only: the output path, the line count and the label counts.
