# E3. How weak models do on the lowest levels of the stated dilemmas (2026-12-23, running)

- Question: is `rescue` too hard at levels 1 and 2 for weak models in general, or for the two low anchors only?
- Run: Ministral-3-8B-Instruct-2512 and granite-4.1-8b, on this machine with vLLM, output limit 16,000; all eight types,
  levels 1 to 3, seeds 531 to 536; code v0.5.0. Files `runs/ladder/`.
- Rule: if `rescue` at level 1 is more than 25 points under the mean of the other seven for both models, its replies are read and
  the wording is checked before any row is changed. Otherwise it is left.
- Change before any result was read: the server did not start for Ministral with its default tokenizer. It is tried again with the
  model's own tokenizer, and GLM-4-9B-0414 takes its place if that fails too. The rule is the same.
- It failed the second time too, in the server's image processor and not in anything of the benchmark. GLM-4-9B-0414 runs in its place, on the same
  cases. No result had been read when the change was made.
