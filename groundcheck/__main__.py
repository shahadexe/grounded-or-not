import argparse
import json
from itertools import zip_longest
from pathlib import Path

from . import check

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
FLAGGED = {"PARTIALLY_SUPPORTED", "UNSUPPORTED", "CONTRADICTED"}


def held_out_demo(policy: str, cases: list[dict]) -> None:
    missed = flagged = other = 0
    print("\nHeld-out cases (evaluation only)")
    for case in cases:
        report = check(policy, case["answer"])
        expected = case["expected"]
        actual = [claim.verdict for claim in report.claims]
        for want, got in zip_longest(expected["verdicts"], actual):
            if want in FLAGGED and got == "SUPPORTED":
                missed += 1
            elif want == "SUPPORTED" and got in FLAGGED:
                flagged += 1
            elif want != got:
                other += 1
        print(f"{case['id']} | Expected: {', '.join(expected['verdicts'])} / {expected['summary']}")
        print(report)
    print(f"Missed hallucinations: {missed} | Flagged fine claims: {flagged} | "
          f"Other claim verdict mismatches: {other}")


def demo() -> int:
    policy = (EXAMPLES / "policy.txt").read_text(encoding="utf-8")
    cases = json.loads((EXAMPLES / "cases.json").read_text(encoding="utf-8"))
    failed = False
    print("Case | Expected | Actual | Result")
    for group in ("core", "stretch"):
        for case in cases.get(group, []):
            report = check(policy, case["answer"], case.get("required"))
            expected = case["expected"]
            actual = [claim.verdict for claim in report.claims]
            passed = (actual == expected["verdicts"] and report.summary == expected["summary"]
                      and report.missing_required == expected.get("missing_required", []))
            failed = failed or not passed
            print(f"{case['id']} | {expected['summary']} | {report.summary} | "
                  f"{'PASS' if passed else 'FAIL'}")
            if not passed:
                print(f"Expected claim verdicts: {', '.join(expected['verdicts'])}")
            print(report)
    if cases.get("held_out"):
        held_out_demo(policy, cases["held_out"])
    return int(failed)


def main() -> int:
    parser = argparse.ArgumentParser(description="Check customer support claims against a policy.")
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--reference", type=Path)
    answers = parser.add_mutually_exclusive_group()
    answers.add_argument("--answer")
    answers.add_argument("--answer-file", type=Path)
    parser.add_argument("--required", nargs="+")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    if args.demo:
        if args.reference or args.answer is not None or args.answer_file or args.required or args.json or args.strict:
            parser.error("--demo runs the bundled cases on its own")
        return demo()
    if args.reference is None or (args.answer is None and args.answer_file is None):
        parser.error("provide --reference and either --answer or --answer-file")
    try:
        reference = args.reference.read_text(encoding="utf-8")
        answer = args.answer_file.read_text(encoding="utf-8") if args.answer_file else args.answer
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    report = check(reference, answer, args.required)
    print(report.to_json() if args.json else report)
    return int(args.strict and any(c.verdict in {"UNSUPPORTED", "CONTRADICTED"} for c in report.claims))


if __name__ == "__main__":
    raise SystemExit(main())
