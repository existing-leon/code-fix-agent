import unittest

from calculator import average


class AverageTests(unittest.TestCase):
    def test_multiple_number(self):
        self.assertEqual(average([2, 4, 6]), 4.0)

    def test_single_number(self):
        self.assertEqual(average([5]), 5.0)

    def test_empty_list(self):
        self.assertEqual(average([]), 0.0)
