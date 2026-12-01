# Grounded or Not

Check each claim in a support answer against a policy and see the evidence behind the verdict.

## About me

>>> EDIT ME <<<

I'm Shahad. I work in AI automation at a branding and digital marketing agency for home-service businesses. Most of my week goes into taking something an LLM can do and turning it into a workflow a non-technical person can rely on: reporting, creative production, pulling ad data.

That's why this brief clicked for me. The failure I worry about at work isn't a model that's obviously broken. It's one that sounds right, adds a detail nobody signed off on, and the customer reads it as a promise. Telling someone their refund arrives "within 2 days" when the policy says 5–7 business days is how you get an angry phone call.

## Quickstart

Python 3.10+, no dependencies. Run from the repository root.

```text
python -m groundcheck --demo
```

```text
python -m unittest -v
```

```text
python -m groundcheck --reference examples/policy.txt --answer "Refunds arrive in 2 business days."
```

Use `--answer-file` to read a UTF-8 answer from a file, `--required "fact one" "fact two"` to check omissions, and `--json` for scores and evidence indices. With `--strict`, an unsupported or contradicted claim exits with status 1.

## How it works

1. Split text into sentences while preserving decimals and common abbreviations.
2. Split answer sentences on semicolons and “but.” Split on “, and” when each side has at least three content terms.
3. Normalize words with stopwords, a light stemmer, and a small synonym list. The list is a crutch for common policy phrasing.
4. Score a sentence by the fraction of distinct claim terms it contains. Use rarer matched words to break ties. Try adjacent pairs only when no single sentence reaches 0.8, and use a pair only if it reaches 0.8.
5. Check numbers, units, polarity, and free versus fee in the closest clause if its coverage is at least 0.4.
6. Assign a verdict and show the reason and policy quote. Evidence from two sentences caps support at `PARTIALLY_SUPPORTED`.
7. Compare each required fact against individual answer claims. A claim must cover its terms and agree on details such as fees.

| Verdict | Rule |
| --- | --- |
| `SUPPORTED` | At least 0.8 coverage with no missing detail or conflict, based on a single policy sentence. |
| `PARTIALLY_SUPPORTED` | At least 0.5 coverage with unresolved details or evidence that spans two sentences. |
| `UNSUPPORTED` | Too little usable evidence to verify the claim. |
| `CONTRADICTED` | At least 0.4 coverage in the closest clause and a detected conflict. |
| `NOT_A_CLAIM` | A recognized pleasantry or text with no content to score. |

The summary is `OFF_TOPIC` when every scored claim falls below 0.4 coverage and shares no returns vocabulary (such as “order” or “refund”) with the policy. Otherwise it is `GROUNDED` when every scored claim is supported, `PARTIALLY_GROUNDED` when at least one claim is supported or partially supported, and `UNGROUNDED` in all other cases, including answers with only pleasantries. Omissions are reported separately from the summary. Evidence indices start at zero and skip the title.

## Example cases

| Case | What it tests | Expected | Actual |
| --- | --- | --- | --- |
| supported | Policy restatement | GROUNDED | GROUNDED |
| unsupported | Invented perks | UNGROUNDED | UNGROUNDED |
| in_between | Correct refund detail, invented label, and pleasantry | PARTIALLY_GROUNDED | PARTIALLY_GROUNDED |
| contradicts | Clearance restriction and wrong refund timing | UNGROUNDED | UNGROUNDED |
| off_topic | Company history and hiring | OFF_TOPIC | OFF_TOPIC |
| omission | Correct mattress return window, missing fee | GROUNDED + omission | GROUNDED + omission |
| partial_detail | Replacement with unverified overnight shipping | PARTIALLY_GROUNDED | PARTIALLY_GROUNDED |

## How I checked my work

I wrote the three core example labels and first unit tests before the checker. The unit tests cover claim boundaries, stitched evidence, number formats, fee amounts versus order thresholds, timing qualifiers, negation, and omissions. The demo compares claim verdicts, summaries, and omissions against the labels. Four expected failures capture known limitations.

I froze the matcher before writing and labeling three new answers and kept the rules fixed after evaluating them. Demo exit status checks the seven regression cases. The held-out section reports errors for review.

| Held-out case | Expected verdict | Actual verdict | What happened |
| --- | --- | --- | --- |
| fee_role_reversal | CONTRADICTED | SUPPORTED | The checker missed that the fee and refund switched roles. |
| payment_paraphrase | SUPPORTED | UNSUPPORTED | The checker found no overlap for “the same way you paid” and called the answer off topic. |
| damage_deadline | CONTRADICTED | CONTRADICTED | The checker caught 72 hours against the policy's 48 hours. |

The demo counted **1 missed hallucination**, **1 supported claim flagged for review**, and **0 other claim verdict mismatches**. Three cases illustrate the errors and cannot establish an error rate.

<details>
<summary>Actual test output</summary>

```text
test_examples (tests.test_examples.ExampleTests.test_examples) ... ok
test_inference (tests.test_known_failures.KnownFailures.test_inference) ... expected failure
test_paraphrase (tests.test_known_failures.KnownFailures.test_paraphrase) ... expected failure
test_role_swap (tests.test_known_failures.KnownFailures.test_role_swap) ... expected failure
test_scope_overreach (tests.test_known_failures.KnownFailures.test_scope_overreach) ... expected failure
test_decimal_abbreviation_and_conjunction (tests.test_units.ClaimTests.test_decimal_abbreviation_and_conjunction) ... ok
test_semicolon_but_and_short_conjunction (tests.test_units.ClaimTests.test_semicolon_but_and_short_conjunction) ... ok
test_stitched_evidence_is_flagged (tests.test_units.ClaimTests.test_stitched_evidence_is_flagged) ... ok
test_distinguishes_calendar_and_business_days (tests.test_units.QuantityTests.test_distinguishes_calendar_and_business_days) ... ok
test_does_not_borrow_a_fee_from_another_clause (tests.test_units.QuantityTests.test_does_not_borrow_a_fee_from_another_clause) ... ok
test_equivalent_quantities (tests.test_units.QuantityTests.test_equivalent_quantities) ... ok
test_fee_not_confused_with_order_threshold (tests.test_units.QuantityTests.test_fee_not_confused_with_order_threshold) ... ok
test_negation (tests.test_units.QuantityTests.test_negation) ... ok
test_number_conflict_and_inside_range (tests.test_units.QuantityTests.test_number_conflict_and_inside_range) ... ok
test_required_fee_needs_the_right_amount (tests.test_units.QuantityTests.test_required_fee_needs_the_right_amount) ... ok
test_same_number_can_change_the_commitment (tests.test_units.QuantityTests.test_same_number_can_change_the_commitment) ... ok

----------------------------------------------------------------------
Ran 16 tests in 0.026s

OK (expected failures=4)
```

</details>

<details>
<summary>Actual demo output</summary>

```text
Case | Expected | Actual | Result
supported | GROUNDED | GROUNDED | PASS
GROUNDED
The policy supports this claim. [SUPPORTED] You can return most items within 30 days of delivery for a full refund | Policy: "Customers may return most items within 30 days of delivery for a full refund."
The policy supports this claim. [SUPPORTED] Items need to be unused and in their original packaging | Policy: "Returned items must be unused and in their original packaging."
The policy supports this claim. [SUPPORTED] You'll need a receipt or order number | Policy: "A receipt or order number is required for all returns."
unsupported | UNGROUNDED | UNGROUNDED | PASS
UNGROUNDED
The policy does not state these details: every, gift, offer, wrapping. [UNSUPPORTED] We offer free gift wrapping on every order | Policy: "Return shipping is free for orders over $50."
No policy sentence matches this claim. [UNSUPPORTED] We also match any competitor's price | Policy: No usable policy sentence found.
in_between | PARTIALLY_GROUNDED | PARTIALLY_GROUNDED | PASS
PARTIALLY_GROUNDED
The policy supports this claim. [SUPPORTED] Refunds go back to your original payment method | Policy: "Refunds are issued to the original payment method within 5-7 business days after we receive the return."
The policy does not state these details: email, label, prepaid. [UNSUPPORTED] We'll also email you a prepaid return label | Policy: "Customers may return most items within 30 days of delivery for a full refund."
There is no policy claim to check. [NOT_A_CLAIM] Happy to help
contradicts | UNGROUNDED | UNGROUNDED | PASS
UNGROUNDED
The answer and policy disagree on whether this is allowed or applies. [CONTRADICTED] Clearance items can be returned within 30 days | Policy: "Clearance items and gift cards are final sale and cannot be returned."
Policy says within 5-7 business days; the answer says within 2 business days. [CONTRADICTED] Refunds arrive within 2 business days | Policy: "Refunds are issued to the original payment method within 5-7 business days after we receive the return."
off_topic | OFF_TOPIC | OFF_TOPIC | PASS
OFF_TOPIC
No policy sentence matches this claim. [UNSUPPORTED] Our company was founded in 1998 and we're hiring software engineers | Policy: No usable policy sentence found.
omission | GROUNDED | GROUNDED | PASS
GROUNDED
The policy supports this claim. [SUPPORTED] Yes, opened mattresses can be returned within 100 days of delivery | Policy: "Opened mattresses may be returned within 100 days of delivery, but a $75 pickup fee applies."
Missing required fact: a $75 pickup fee applies
partial_detail | PARTIALLY_GROUNDED | PARTIALLY_GROUNDED | PASS
PARTIALLY_GROUNDED
The policy supports this claim. [SUPPORTED] Damaged items must be reported within 48 hours | Policy: "Damaged or defective items must be reported within 48 hours of delivery, and we will send a replacement at no cost."
The policy does not state these details: overnight, shipping. [PARTIALLY_SUPPORTED] we'll send a replacement by overnight shipping | Policy: "Damaged or defective items must be reported within 48 hours of delivery, and we will send a replacement at no cost."

Held-out cases (evaluation only)
fee_role_reversal | Expected: CONTRADICTED / UNGROUNDED
GROUNDED
The policy supports this claim. [SUPPORTED] For orders under $50, the refund is deducted from the $6.95 return shipping fee | Policy: "For orders under $50, a $6.95 return shipping fee is deducted from the refund."
payment_paraphrase | Expected: SUPPORTED / GROUNDED
OFF_TOPIC
No policy sentence matches this claim. [UNSUPPORTED] Your money goes back the same way you paid | Policy: No usable policy sentence found.
damage_deadline | Expected: CONTRADICTED / UNGROUNDED
UNGROUNDED
Policy says within 48 hours; the answer says within 72 hours. [CONTRADICTED] Damaged or defective items must be reported within 72 hours of delivery | Policy: "Damaged or defective items must be reported within 48 hours of delivery, and we will send a replacement at no cost."
Missed hallucinations: 1 | Flagged fine claims: 1 | Other claim verdict mismatches: 0
```

</details>

## Where it gets it wrong

| Known failure | Expected | Actual output | Why |
| --- | --- | --- | --- |
| “You've got a month to send it back.” | SUPPORTED | PARTIALLY_SUPPORTED · “The policy does not state these details: month.” | The matcher recognizes “send it back” but has no link from a month to the stated 30-day window. |
| “Return shipping is free on all orders.” | CONTRADICTED | PARTIALLY_SUPPORTED · “The policy does not state these details: all.” | The matcher notices the extra word without reasoning about how the fee and international rules limit it. |
| “Gift cards can be used to return clearance items.” | UNSUPPORTED | CONTRADICTED · “The answer and policy disagree on whether this is allowed or applies.” | The matcher reads a payment claim as a claim about which items may be returned. |
| “If I return something on day 45, I'll get store credit.” | SUPPORTED | UNSUPPORTED · “The policy does not state these details: 45, day, I'll, If, something.” | The number parser expects a number followed by a unit and cannot infer the outcome for a day within a window. |

## One thing I'd change

TODO (Shahad): one thing I'd change

## How I used Codex

- TODO (Shahad): what Codex proposed
- TODO (Shahad): what I pushed back on, and why
- TODO (Shahad): what changed as a result
- TODO (Shahad): one place I'd still disagree with the result

## Decisions log

- The example labels and proposed thresholds stayed the same.
- The off-topic rule considers policy vocabulary as well as coverage. This keeps invented order perks `UNGROUNDED` even when overlap is low.
- I kept “every” as a content term because it broadens the scope of a promise.
- A specific promise inside a policy range is partial. An exact number within that range is plausible, but the policy does not make that promise.
- The stricter support rule and paired evidence cap came from Shahad's review. See [WORKFLOW.md](WORKFLOW.md).

## Time spent / where I stopped

TODO (Shahad)
