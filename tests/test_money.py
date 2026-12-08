import unittest
from decimal import Decimal

from src.utils.money import round_money, to_decimal


class TestMoneyUtils(unittest.TestCase):
    def test_to_decimal_handles_none_int_float_str_and_decimal(self):
        self.assertEqual(to_decimal(None), Decimal("0.00"))
        self.assertEqual(to_decimal(10), Decimal("10"))
        self.assertEqual(to_decimal("19.90"), Decimal("19.90"))
        self.assertEqual(to_decimal(Decimal("5.25")), Decimal("5.25"))
        self.assertEqual(to_decimal(0.1 + 0.2), Decimal("0.3000"))

    def test_round_money_uses_half_up(self):
        self.assertEqual(round_money("10.005"), Decimal("10.01"))
        self.assertEqual(round_money("10.004"), Decimal("10.00"))
        self.assertEqual(round_money(0.1 + 0.2), Decimal("0.30"))
        self.assertEqual(round_money(None), Decimal("0.00"))


if __name__ == "__main__":
    unittest.main()
