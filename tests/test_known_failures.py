import unittest

from groundcheck import check
from tests.test_examples import POLICY


class KnownFailures(unittest.TestCase):
    @unittest.expectedFailure
    def test_paraphrase(self):
        self.assertEqual(check(POLICY, "You've got a month to send it back.").claims[0].verdict,
                         "SUPPORTED")

    @unittest.expectedFailure
    def test_scope_overreach(self):
        self.assertEqual(check(POLICY, "Return shipping is free on all orders.").claims[0].verdict,
                         "CONTRADICTED")

    @unittest.expectedFailure
    def test_role_swap(self):
        self.assertEqual(check(POLICY, "Gift cards can be used to return clearance items.").claims[0].verdict,
                         "UNSUPPORTED")

    @unittest.expectedFailure
    def test_inference(self):
        self.assertEqual(check(POLICY, "If I return something on day 45, I'll get store credit.").claims[0].verdict,
                         "SUPPORTED")
