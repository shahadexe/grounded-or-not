from collections import Counter
from dataclasses import dataclass

from .claims import PLEASANTRIES, clauses, sentences, split_claims
from .report import ClaimResult, Report
from .text import display_terms, negative, quantities, terms

SUPPORT_THRESHOLD = 0.8
PARTIAL_THRESHOLD = 0.5
TOPIC_THRESHOLD = 0.4
POLICY_TERMS = {"return", "refund", "order", "receipt", "shipp", "fee", "exchange", "replacement"}


@dataclass
class Evidence:
    quotes: list[str]
    indices: list[int]
    words: set[str]


def coverage(wanted: set[str], found: set[str]) -> float:
    return len(wanted & found) / len(wanted) if wanted else 0.0


def compare_details(claim: str, policy: str) -> tuple[list[str], list[str]]:
    conflicts, unverified = [], []
    policy_numbers = quantities(policy)
    for answer in quantities(claim):
        comparable = [q for q in policy_numbers if (q.unit, q.role) == (answer.unit, answer.role)]
        same_value = [q for q in comparable if (q.low, q.high) == (answer.low, answer.high)]
        if any(q.bound == answer.bound for q in same_value):
            continue
        if same_value and answer.role == "threshold":
            conflicts.append(f"Policy says {same_value[0].label}; the answer says {answer.label}.")
        elif any(q.low <= answer.low <= answer.high <= q.high for q in comparable):
            labels = " or ".join(q.label for q in comparable)
            unverified.append(f"Policy gives {labels}; the answer promises {answer.label}.")
        elif comparable:
            labels = " or ".join(q.label for q in comparable)
            conflicts.append(f"Policy says {labels}; the answer says {answer.label}.")
        else:
            different_days = [q for q in policy_numbers
                              if {q.unit, answer.unit} == {"day", "business day"}]
            if different_days:
                labels = " or ".join(q.label for q in different_days)
                conflicts.append(f"Policy says {labels}; the answer uses {answer.label}.")
            else:
                unverified.append(f"The policy does not give this figure: {answer.label}.")

    if negative(claim) != negative(policy):
        conflicts.append("The answer and policy disagree on whether this is allowed or applies.")
    if ("free" in terms(claim) and "fee" in terms(policy)
            or "fee" in terms(claim) and "free" in terms(policy)):
        conflicts.append("One mentions a fee and the other describes it as free.")
    return conflicts, unverified


def covers_fact(fact: str, claim: str) -> bool:
    wanted = terms(fact)
    if not wanted and not quantities(fact):
        return False
    if not wanted <= terms(claim):
        return False
    conflicts, unverified = compare_details(fact, claim)
    return not (conflicts or unverified)


def check(reference: str, answer: str, required: list[str] | None = None) -> Report:
    # A standalone title ending in “Policy” is a heading, not evidence.
    first, newline, rest = reference.partition("\n")
    if newline and first.rstrip().lower().endswith(" policy"):
        reference = rest
    singles = [Evidence([quote], [index], terms(quote))
               for index, quote in enumerate(sentences(reference, keep_end=True))]
    pairs = [Evidence(a.quotes + b.quotes, a.indices + b.indices, a.words | b.words)
             for a, b in zip(singles, singles[1:])]
    frequency = Counter(word for single in singles for word in single.words)

    def assess(claim: str) -> ClaimResult:
        wanted = terms(claim)
        if claim.lower().replace("’", "'") in PLEASANTRIES or (not wanted and not quantities(claim)):
            return ClaimResult(claim, "NOT_A_CLAIM", reasons=["There is no policy claim to check."])

        def rank(words: set[str]) -> tuple[float, float]:
            # A specific product name breaks ties against common words such as “return”.
            return coverage(wanted, words), sum(1 / frequency[word] for word in sorted(wanted & words))

        best = max(singles, key=lambda e: rank(e.words), default=Evidence([], [], set()))
        if pairs and coverage(wanted, best.words) < SUPPORT_THRESHOLD:
            pair = max(pairs, key=lambda e: rank(e.words))
            if coverage(wanted, pair.words) >= SUPPORT_THRESHOLD:
                best = pair

        score = coverage(wanted, best.words)
        if not score:
            return ClaimResult(claim, "UNSUPPORTED", score, reasons=[
                "No policy sentence matches this claim.",
            ])
        local = max((part for quote in best.quotes for part in clauses(quote)),
                    key=lambda part: rank(terms(part)))
        paired = len(best.indices) == 2
        conflicts, unverified = [], []
        if coverage(wanted, terms(local)) >= TOPIC_THRESHOLD:
            conflicts, unverified = compare_details(claim, local)
        elif quantities(claim):
            unverified.append("No single policy clause verifies the figures in the answer.")
        missing = wanted - best.words - {"not", "no", "never"}
        if conflicts:
            verdict, reasons = "CONTRADICTED", conflicts
        elif score >= SUPPORT_THRESHOLD and not (missing or unverified or paired):
            verdict, reasons = "SUPPORTED", ["The policy supports this claim."]
        else:
            verdict = "PARTIALLY_SUPPORTED" if score >= PARTIAL_THRESHOLD else "UNSUPPORTED"
            reasons = unverified
            if missing:
                details = ", ".join(display_terms(claim, missing))
                reasons.append(f"The policy does not state these details: {details}.")
            if paired:
                reasons.append("The match uses two sentences that may describe separate rules.")
            if not reasons:
                reasons = ["The policy does not say enough to verify this claim."]
        return ClaimResult(claim, verdict, score, best.quotes, best.indices, reasons)

    results = [assess(claim) for claim in split_claims(answer)]
    scored = [item for item in results if item.score is not None]
    verdicts = {item.verdict for item in scored}
    domain = POLICY_TERMS & frequency.keys()
    if scored and all(item.score < TOPIC_THRESHOLD and not (terms(item.claim) & domain)
                      for item in scored):
        summary = "OFF_TOPIC"
    elif verdicts == {"SUPPORTED"}:
        summary = "GROUNDED"
    elif verdicts & {"SUPPORTED", "PARTIALLY_SUPPORTED"}:
        summary = "PARTIALLY_GROUNDED"
    else:
        summary = "UNGROUNDED"
    missing = [fact for fact in required or [] if not any(covers_fact(fact, item.claim) for item in scored)]
    return Report(results, summary, missing)
