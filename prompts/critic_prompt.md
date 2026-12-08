# Critic instructions (flag only)

Read ONLY /home/claude/p4/tasks/critic_task.json. Do not open any other file under /home/claude.

It holds `vectors` (definition, illustrative examples, fixed attack steps), `controls` (title, NIST
statement, SL5 guidance) and `items`: control–vector pairs with the labels two independent mappers
gave (A and B), the step each named, their evidence quotes and rationales. Labels: Direct = what the
control requires prevents or materially hinders a step; Conditional = only under a stated condition;
Supporting = contributes without hindering a step (detects, responds, governs, enables); None.

For EVERY item, check against the control text and the steps:
1. Does the evidence quote actually support the claim against the named step?
2. Is credit given for something the control does not require (over-credit)?
3. Is there a step the control clearly hinders that a mapper rating it lower missed (under-credit)?

Output one JSON object per line to /home/claude/p4/out/critic/flags.jsonl (create the directory), in item order:
{"control": "...", "vector": "...", "verdict": "ok" | "over-credit" | "under-credit" | "unclear",
 "target": "A" | "B" | "both" | "", "suggested": "<label you would give>", "reason": "<= 30 words"}
Use "ok" when the labels are defensible as given (for a pair where A and B differ, name which one you
find better supported in `suggested` and use "over-credit"/"under-credit" with `target`).
You are flagging only; nothing you write changes the mapping. Verify one line per item, then reply with
only: the path, the line count and the verdict counts.
