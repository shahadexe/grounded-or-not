import unittest

from groundcheck import check
from groundcheck.claims import split_claims


class ClaimTests(unittest.TestCase):
    def test_decimal_abbreviation_and_conjunction(self):
        answer = "Fees, e.g. $6.95, are deducted from refunds, and original packaging is required."
        self.assertEqual(split_claims(answer), [
            "Fees, e.g. $6.95, are deducted from refunds",
            "original packaging is required",
        ])

    def test_semicolon_but_and_short_conjunction(self):
        answer = "Bring a receipt, and wait; refunds take 5 days, but pickups cost $75."
        self.assertEqual(split_claims(answer), [
            "Bring a receipt, and wait", "refunds take 5 days", "pickups cost $75",
        ])

    def test_stitched_evidence_is_flagged(self):
        report = check("Premium items get refunds. Store credit is available within 30 days.",
                       "Premium items get store credit within 30 days.")
        result = report.claims[0]
        self.assertEqual(result.verdict, "PARTIALLY_SUPPORTED")
        self.assertEqual(result.evidence_indices, [0, 1])


class QuantityTests(unittest.TestCase):
    def test_equivalent_quantities(self):
        pairs = [
            ("Refunds arrive in 5-7 business days.", "Refunds arrive in 5–7 business days."),
            ("Return shipping costs $6.95.", "Return shipping costs $6.95."),
            ("Returns are accepted within thirty days.", "Returns are accepted within 30 days."),
            ("Returns get store credit between 31 and 60 days.", "Returns get store credit in 31-60 days."),
        ]
        for reference, answer in pairs:
            with self.subTest(answer=answer):
                self.assertEqual(check(reference, answer).claims[0].verdict, "SUPPORTED")

    def test_number_conflict_and_inside_range(self):
        policy = "Refunds arrive in 5-7 business days."
        for days, expected in [(2, "CONTRADICTED"), (6, "PARTIALLY_SUPPORTED")]:
            with self.subTest(days=days):
                claim = check(policy, f"Refunds arrive in {days} business days.").claims[0]
                self.assertEqual(claim.verdict, expected)
                self.assertIn("5-7 business days", claim.reasons[0])

    def test_fee_not_confused_with_order_threshold(self):
        policy = "Orders under $50 incur a $6.95 return shipping fee."
        for value, verdict in [("6.95", "SUPPORTED"), ("50", "CONTRADICTED")]:
            with self.subTest(value=value):
                result = check(policy, f"The return shipping fee is ${value}.").claims[0]
                self.assertEqual(result.verdict, verdict)

    def test_distinguishes_calendar_and_business_days(self):
        result = check("Refunds arrive in 5 business days.", "Refunds arrive in 5 days.").claims[0]
        self.assertEqual(result.verdict, "CONTRADICTED")

    def test_does_not_borrow_a_fee_from_another_clause(self):
        result = check("Opened mattresses may be returned, but a $75 pickup fee applies.",
                       "Opened mattresses may be returned within 75 days.").claims[0]
        self.assertEqual(result.verdict, "PARTIALLY_SUPPORTED")

    def test_negation(self):
        result = check("Clearance items cannot be returned.", "Clearance items can be returned.").claims[0]
        self.assertEqual(result.verdict, "CONTRADICTED")

    def test_required_fee_needs_the_right_amount(self):
        policy = "A $75 pickup fee applies."
        for amount, missing in [(75, []), (50, [policy])]:
            with self.subTest(amount=amount):
                answer = f"A ${amount} pickup fee applies."
                self.assertEqual(check(policy, answer, [policy]).missing_required, missing)

    def test_same_number_can_change_the_commitment(self):
        cases = [
            ("Return shipping is free on orders over $50.",
             "Return shipping is free on orders under $50.", "CONTRADICTED"),
            ("Refunds arrive within 7 days.", "Refunds arrive in 7 days.", "PARTIALLY_SUPPORTED"),
        ]
        for reference, answer, verdict in cases:
            with self.subTest(answer=answer):
                self.assertEqual(check(reference, answer).claims[0].verdict, verdict)
