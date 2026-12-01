# Build workflow

Shahad (`shahadexe`) set the project brief, reviewed Codex's initial plan, and supplied the support operations judgment behind the four revisions below. Codex proposed the initial design and drafted this record.

## Phase 0 · Plan review

Codex proposed a small checker using Python's standard library. It would split answers into claims, find policy evidence using word overlap, check for conflicts, and report a verdict for each claim. Shahad reviewed the plan before implementation and asked for these changes:

| Shahad's feedback | Revised design |
| --- | --- |
| A made-up customer promise costs more than a quick agent review. | Give borderline claims `PARTIALLY_SUPPORTED`. Require clear evidence and no unresolved details for `SUPPORTED`. Show both directions of held-out errors in the demo. |
| Fees, deadlines, and refund windows deserve the strongest checks. | Compare normalized quantities and units in the relevant policy clause. Test dash variants, currency decimals, spelled-out numbers, “between” ranges, and a number inside a range. |
| Two half-matches can make a claim look grounded. | Try adjacent pairs only if no single sentence meets the support threshold. Quote both sentences when a pair is selected. Cap pair-based results at `PARTIALLY_SUPPORTED` and test a false match that the cap prevents. |
| A support lead needs to know what to check. | Put the plain-English reason first and quote the best policy evidence for flagged claims. Keep numeric scores in JSON. If the reference has no usable evidence, say so. |

The numeric rule treats “6 business days” against “5–7 business days” as `PARTIALLY_SUPPORTED`. Six is compatible with the policy window, but promising six days makes a commitment the policy does not make. An out-of-range value for the same commitment is a conflict. A quantity with no comparable policy value is an unverified detail.

The held-out demo counts a **missed hallucination** when the checker says `SUPPORTED` for a claim that should be flagged. It counts a **flagged fine claim** when the checker flags a claim that should be `SUPPORTED`. Other verdict differences are shown separately so all mismatches are visible.

## Implementation and verification record

Shahad approved the revised plan. Codex wrote the three core labels and the initial boundary, evidence, and number tests before writing the checker. The first test run failed because the package did not exist yet. The implemented core passed all three examples.

Two additional tests checked what happens when the answer keeps the same number but changes the commitment. The checker now flags a reversed price threshold as a contradiction and an exact date in place of a deadline as partial. Both tests failed before the fix and passed afterward. The core labels stayed the same.

The core was committed after Shahad supplied the local Git identity. Codex added the stretch example labels, verified that the omission and off-topic tests failed before their implementation, and then committed those features and four expected failures. All seven examples passed.

After freezing the matcher, Codex wrote and labeled three fresh answers. The demo applied Shahad's two error counts. It missed a reversal of the fee and refund, flagged a valid payment paraphrase, and caught a wrong reporting deadline. The matcher was left as measured. The README records the actual runs and limitations.

## Submission review

Shahad asked Codex to carry out the final review and prepare the submission in his voice. Codex drafted the README from Shahad's feedback, kept the employer generic, reworded the core examples without changing their labels, and ran both commands in PowerShell. Two initial rewrites showed that “keep” and “goes back” can weaken a lexical match. The final examples use clearer wording for those two facts. Codex ran two additional spot checks separately from the held-out set. The thresholds, matcher, and original held-out labels stayed fixed.
