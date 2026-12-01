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

Use `--answer-file` to read a UTF-8 answer from a file and `--json` for scores and evidence indices. With `--strict`, an unsupported or contradicted claim exits with status 1.

## How it works

1. Split text into sentences while preserving decimals and common abbreviations.
2. Split answer sentences on semicolons and “but.” Split on “, and” when each side has at least three content terms.
3. Normalize words with stopwords, a light stemmer, and a small synonym list. The list is a crutch for common policy phrasing.
4. Score a sentence by the fraction of distinct claim terms it contains. Use rarer matched words to break ties. Try adjacent pairs only when no single sentence reaches 0.8, and use a pair only if it reaches 0.8.
5. Check numbers, units, polarity, and free versus fee in the closest clause if its coverage is at least 0.4.
6. Assign a verdict and show the reason and policy quote. An adjacent pair can provide context and caps support at `PARTIALLY_SUPPORTED`.

| Verdict | Rule |
| --- | --- |
| `SUPPORTED` | At least 0.8 coverage with no missing detail or conflict, based on a single policy sentence. |
| `PARTIALLY_SUPPORTED` | At least 0.5 coverage with unresolved details or evidence that spans two sentences. |
| `UNSUPPORTED` | Too little usable evidence to verify the claim. |
| `CONTRADICTED` | At least 0.4 coverage in the closest clause and a detected conflict. |
| `NOT_A_CLAIM` | A recognized pleasantry or text with no content to score. |

The summary is `GROUNDED` when every scored claim is supported and `PARTIALLY_GROUNDED` when some claim is supported or partially supported. Every other answer, including one with only pleasantries, is `UNGROUNDED` in the core. Evidence indices are zero-based and skip the title.

## Example cases

| Case | What it tests | Expected | Actual |
| --- | --- | --- | --- |
| supported | Policy restatement | GROUNDED | GROUNDED |
| unsupported | Invented perks | UNGROUNDED | UNGROUNDED |
| in_between | Correct refund detail, invented label, and pleasantry | PARTIALLY_GROUNDED | PARTIALLY_GROUNDED |

## How I checked my work

The three example verdicts and the first unit tests were written before the checker. The unit tests cover claim boundaries, stitched evidence, number formats, fee amounts versus order thresholds, timing qualifiers, and negation. The demo compares claim verdicts and summaries against the labels.

## Where it gets it wrong

Word overlap can miss paraphrases and confuse which part of a policy sentence applies to a claim. The core checks a small set of number formats and uses clause boundaries as a shortcut for scope.

## One thing I'd change

TODO (Shahad): one thing I'd change

## How I used Codex

- TODO (Shahad): what Codex proposed
- TODO (Shahad): what I pushed back on, and why
- TODO (Shahad): what changed as a result
- TODO (Shahad): one place I'd still disagree with the result

## Decisions log

- The core labels and proposed thresholds stayed the same.
- A specific promise inside a policy range is partial. An exact number within that range is plausible, but the policy does not make that promise.
- The stricter support rule and paired evidence cap came from Shahad's review. See [WORKFLOW.md](WORKFLOW.md).

## Time spent / where I stopped

TODO (Shahad)
