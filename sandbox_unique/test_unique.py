import unittest

from unique import unique


class UniqueTests(unittest.TestCase):
    def test_preserve_order(self):
        self.assertEqual(
            unique(["b", "a", "b", "c", "a"]),
            ["b", "a", "c"]
        )

    def test_empty(self):
        self.assertEqual(unique([]), [])

    def test_input_unchanged(self):
        items = ["b", "a", "b"]
        unique(items)
        self.assertEqual(items, ["b", "a", "b"])
