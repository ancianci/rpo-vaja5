# Avtomatizirani testi delitve stroskov in poravnav

import unittest

from settlements.calculations import split_expense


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


if __name__ == "__main__":
    unittest.main()