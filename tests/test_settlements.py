# Avtomatizirani testi delitve stroskov in poravnav

import unittest

from settlements.calculations import (
    split_expense,
    calculate_paid,
    calculate_balances,
    calculate_debts
)

class TestSplitExpense(unittest.TestCase):

    def test_equal_split(self):
        result = split_expense(9000, [1, 2, 3])

        self.assertEqual(result, {
            1: 3000,
            2: 3000,
            3: 3000
        })

    def test_split_with_remainder(self):
        result = split_expense(10000, [1, 2, 3])

        self.assertEqual(result, {
            1: 3334,
            2: 3333,
            3: 3333
        })

    def test_total_amount(self):
        result = split_expense(12599, [1, 2, 3, 4])

        self.assertEqual(sum(result.values()), 12599)

    def test_single_participant(self):
        result = split_expense(5000, [1])

        self.assertEqual(result, {1: 5000})

    def test_invalid_amount(self):
        with self.assertRaises(ValueError):
            split_expense(-500, [1, 2])

    def test_no_participants(self):
        with self.assertRaises(ValueError):
            split_expense(5000, [])

    def test_duplicate_participants(self):
        with self.assertRaises(ValueError):
            split_expense(5000, [1, 1, 2])

class TestCalculateBalances(unittest.TestCase):

    def test_positive_and_negative_balance(self):
        result = calculate_balances(
            [1, 2, 3],
            [(1, 6000), (2, 3000), (1, 1500)]
        )

        self.assertEqual(result[1]["balance_cents"], 4000)
        self.assertEqual(result[2]["balance_cents"], -500)
        self.assertEqual(result[3]["balance_cents"], -3500)

    def test_zero_balance(self):
        result = calculate_balances(
            [1, 2],
            [(1, 5000), (2, 5000)]
        )

        self.assertEqual(result[1]["balance_cents"], 0)
        self.assertEqual(result[2]["balance_cents"], 0)

    def test_no_expenses(self):
        result = calculate_balances([1, 2], [])

        self.assertEqual(result[1]["balance_cents"], 0)
        self.assertEqual(result[2]["balance_cents"], 0)

    def test_sum_of_balances(self):
        result = calculate_balances(
            [1, 2, 3],
            [(1, 10000)]
        )

        total = sum(
            user["balance_cents"]
            for user in result.values()
        )

        self.assertEqual(total, 0)

    def test_invalid_payer(self):
        with self.assertRaises(ValueError):
            calculate_balances([1, 2], [(3, 1000)])


class TestCalculatePaid(unittest.TestCase):

    def test_multiple_expenses(self):
        result = calculate_paid(
            [1, 2, 3],
            [(1, 6000), (2, 3000), (1, 1500)]
        )

        self.assertEqual(result, {
            1: 7500,
            2: 3000,
            3: 0
        })

    def test_no_expenses(self):
        result = calculate_paid([1, 2, 3], [])

        self.assertEqual(result, {1: 0, 2: 0, 3: 0})

    def test_invalid_payer(self):
        with self.assertRaises(ValueError):
            calculate_paid([1, 2], [(3, 1000)])

    def test_invalid_expense(self):
        with self.assertRaises(ValueError):
            calculate_paid([1, 2], [(1, -1000)])

    def test_duplicate_participants(self):
        with self.assertRaises(ValueError):
            calculate_paid([1, 1, 2], [])

class TestCalculateDebts(unittest.TestCase):

    def test_basic_debts(self):
        balances = calculate_balances(
            [1, 2, 3],
            [(1, 6000), (2, 3000), (1, 1500)]
        )

        result = calculate_debts(balances)

        self.assertEqual(result, [
            {
                "debtor_id": 2,
                "creditor_id": 1,
                "amount_cents": 500
            },
            {
                "debtor_id": 3,
                "creditor_id": 1,
                "amount_cents": 3500
            }
        ])

    def test_no_debts(self):
        balances = calculate_balances(
            [1, 2], [(1, 5000), (2, 5000)]
        )

        self.assertEqual(calculate_debts(balances), [])

    def test_multiple_creditors(self):
        balances = {
            1: {"balance_cents": 3000},
            2: {"balance_cents": 2000},
            3: {"balance_cents": -5000}
        }

        result = calculate_debts(balances)

        self.assertEqual(len(result), 2)
        self.assertEqual(
            sum(debt["amount_cents"] for debt in result),
            5000
        )

    def test_invalid_balances(self):
        balances = {
            1: {"balance_cents": 1000},
            2: {"balance_cents": -500}
        }

        with self.assertRaises(ValueError):
            calculate_debts(balances)

    def test_empty_balances(self):
        self.assertEqual(calculate_debts({}), [])

        
if __name__ == "__main__":
    unittest.main()
