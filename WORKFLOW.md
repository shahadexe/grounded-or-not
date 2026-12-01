# How Shahad and Codex built Grounded or Not

I’m Shahad Shahul. I supplied the brief, reviewed the proposed matcher, and approved the revised plan. Codex implemented it, wrote the tests, and ran the evaluation. The decision I cared about most was what a support agent would see when the policy and the answer almost agreed.

## My design review

| What I asked during review | What changed | Where to check it |
| --- | --- | --- |
| Which mistake costs more? A false approval can turn an invented detail into a customer promise. | Borderline matches get flagged. The demo counts missed hallucinations and valid claims flagged for review separately. | [Held-out results](README.md#how-i-checked-my-work) |
| Does “6 business days” really follow from “5–7”? I asked for dedicated tests for numbers and a decision on this case. | Codex proposed partial support for six days and a contradiction for two. I approved that distinction. | [Unit tests](tests/test_units.py), especially `test_number_conflict_and_inside_range` |
| Could two adjacent sentences each supply half the words for a promise neither makes? | I asked for single sentences to be tried first. Codex also capped paired evidence at partial support and tested a false match. | [Unit tests](tests/test_units.py), especially `test_stitched_evidence_is_flagged` |
| Could a support lead decide what to do from the output? A score of 0.43 gives them little to act on. | The human report leads with the reason and quotes the relevant policy when available. JSON also includes the score. | [Actual demo output](README.md#how-i-checked-my-work) |

## What the evaluation showed

I asked Codex to measure errors in both directions because a single pass count would hide which mistakes reached the customer. The frozen checker missed a claim that reversed what gets deducted from what. It also flagged a valid paraphrase about the original payment method. It correctly caught a reporting deadline that changed from 48 to 72 hours. Those three results are why I would keep an agent in the review loop. [Held-out answers and labels](examples/cases.json)

## Build record

1. **Before implementation**, Codex recorded the three core labels from my brief and wrote the initial tests. The first run failed because the package did not yet exist.
2. **During implementation**, Codex added number and evidence tests. Two exposed a reversed price threshold and a deadline rewritten as an exact date. Both failed before the fix and passed afterward.
3. **Before evaluation**, all seven core and stretch examples passed. Codex froze the matcher, then wrote and labeled the three held-out answers. Four expected-failure tests document other limits of word overlap. [Known-failure tests](tests/test_known_failures.py)
4. **At submission**, I asked Codex to prepare the final documentation and reword the core examples. Two draft phrasings, “keep” and “goes back,” triggered false flags. Codex recorded those misses, retained the original labels, and reran the demo and tests in PowerShell. The README includes both command outputs. [Verification record](README.md#how-i-checked-my-work)
