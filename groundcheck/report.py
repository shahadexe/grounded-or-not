import json
from dataclasses import asdict, dataclass, field


@dataclass
class ClaimResult:
    claim: str
    verdict: str
    score: float | None = None
    evidence: list[str] = field(default_factory=list)
    evidence_indices: list[int] = field(default_factory=list)
    reasons: list[str] = field(default_factory=list)


@dataclass
class Report:
    claims: list[ClaimResult]
    summary: str
    missing_required: list[str] = field(default_factory=list)

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2)

    def __str__(self) -> str:
        lines = [self.summary]
        for item in self.claims:
            reason = " ".join(item.reasons)
            quote = " + ".join(f'"{sentence}"' for sentence in item.evidence)
            if not quote and item.verdict != "NOT_A_CLAIM":
                quote = "No usable policy sentence found."
            evidence = f" | Policy: {quote}" if quote else ""
            lines.append(f"{reason} [{item.verdict}] {item.claim}{evidence}")
        lines.extend(f"Missing required fact: {fact}" for fact in self.missing_required)
        return "\n".join(lines)
