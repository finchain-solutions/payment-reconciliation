import contextlib
import io
import os
import tempfile
import unittest
from decimal import Decimal

from reconcile import load, main, reconcile

EXAMPLES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "examples")


def rows(*items):
    return load({"reference": r, "amount": a, "currency": c} for r, a, c in items)


class ReconcileTests(unittest.TestCase):
    def test_all_matched(self):
        data = rows(("p1", "10.00", "EUR"), ("p2", "5.50", "usd"))
        matched, breaks = reconcile(data, data)
        self.assertEqual((matched, breaks), (2, []))

    def test_missing_on_both_sides(self):
        matched, breaks = reconcile(rows(("p1", "1", "EUR")), rows(("p2", "1", "EUR")))
        self.assertEqual(matched, 0)
        self.assertEqual({(b.kind, b.reference) for b in breaks}, {("missing_in_settlement", "p1"), ("missing_in_ledger", "p2")})

    def test_amount_and_currency_differences(self):
        _, breaks = reconcile(rows(("p1", "10.00", "EUR"), ("p2", "10", "EUR")), rows(("p1", "9.99", "EUR"), ("p2", "10", "GBP")))
        self.assertEqual({(b.kind, b.reference) for b in breaks}, {("amount", "p1"), ("currency", "p2")})

    def test_tolerance(self):
        matched, breaks = reconcile(rows(("p1", "10.00", "EUR")), rows(("p1", "9.99", "EUR")), tolerance=Decimal("0.01"))
        self.assertEqual((matched, breaks), (1, []))

    def test_decimal_precision(self):
        matched, _ = reconcile(rows(("p1", "0.30", "EUR")), rows(("p1", "0.3000", "EUR")))
        self.assertEqual(matched, 1)

    def test_duplicates_are_reported_not_matched(self):
        matched, breaks = reconcile(rows(("p1", "10", "EUR")), rows(("p1", "10", "EUR"), ("p1", "10", "EUR")))
        self.assertEqual(matched, 0)
        self.assertEqual([(b.kind, b.reference) for b in breaks], [("duplicate", "p1")])

    def test_bad_input_is_rejected(self):
        for bad in (("p1", "abc", "EUR"), ("", "1", "EUR"), ("p1", "1", ""), ("p1", "NaN", "EUR")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                rows(bad)


class CommandLineTests(unittest.TestCase):
    def run_main(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            return main(["reconcile.py", *args]), out.getvalue(), err.getvalue()

    def test_exit_codes(self):
        ledger, settlement = (os.path.join(EXAMPLES, n) for n in ("ledger.csv", "settlement.csv"))
        self.assertEqual(self.run_main(ledger, ledger)[0], 0)
        code, out, _ = self.run_main(ledger, settlement)
        self.assertEqual((code, out.splitlines()[0]), (1, "matched: 1, breaks: 5"))
        self.assertIn("matched: 2, breaks: 4", self.run_main(ledger, settlement, "5")[1])
        for bad in ((), (ledger,), (ledger, "missing.csv"), (ledger, settlement, "x"), (ledger, settlement, "-1")):
            with self.subTest(bad=bad):
                self.assertEqual(self.run_main(*bad)[0], 2)

    def test_a_broken_file_is_not_reported_as_breaks(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "bad.csv")
            with open(path, "w", encoding="utf-8") as f:
                f.write("reference,amount,currency\np1,ten,EUR\n")
            code, _, err = self.run_main(path, path)
        self.assertEqual(code, 2)
        self.assertIn("line 2", err)


if __name__ == "__main__":
    unittest.main()
