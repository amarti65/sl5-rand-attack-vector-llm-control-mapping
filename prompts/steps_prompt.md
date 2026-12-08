# Attack-step decomposition

Read ONLY /home/claude/p4/tasks/steps_task.json. Do not open any other file under /home/claude.

It lists attack vectors against frontier AI model weights from one threat model: id, name, `definition`
(the threat model's description) and `examples` (illustrative incidents, not the definition).

For EACH vector, write the attack steps an attacker must complete for this vector to lead to theft of
model weights (or of keys/credentials protecting them). Rules:
- 3 to 6 steps, in order, each one concrete action stated in at most 25 words.
- Ground every step in the given text. Steps must describe THIS vector as defined, not generic intrusion.
  Do not add steps the text does not support, except a final step for getting the weights/keys out if
  the vector implies it; mark such a step with "source_phrase": "" and "inferred": true.
- For each grounded step give `source_phrase`: an EXACT contiguous substring (4–20 words) copied from the
  vector's definition or examples that supports it. It is checked by code.
- Step ids are S1, S2, ...

Write to /home/claude/p4/out/steps_draft.json a JSON list, one object per vector, in input order:
{"id": "...", "steps": [{"sid": "S1", "step": "...", "source_phrase": "...", "inferred": false}, ...]}
Verify the file parses and has one entry per input vector. Reply with only the path and the vector count.
