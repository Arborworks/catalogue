import unittest
from validate import problems

GOOD = {"id": "homes", "name": "Homes", "description": "Homes.", "version": "0.1.0",
        "url": "https://example.com/homes.jar", "sha256": "ab" * 32, "requires_arbor": ">=0.3.0",
        "game_version": "26.3", "source": "https://github.com/Arborworks/homes"}


class T(unittest.TestCase):
    def test_good(self):
        self.assertEqual(problems([GOOD]), [])

    def test_empty(self):
        self.assertEqual(problems([]), [])

    def test_bad(self):
        for change in [{"id": "Bad Id"}, {"sha256": "AB" * 32}, {"url": "http://x/a.jar"}, {"url": "https://x/a|b.jar"},
                       {"version": "1.0"}, {"requires_arbor": "0.3"}, {"extra": "x"}, {"name": ""}]:
            self.assertTrue(problems([{**GOOD, **change}]), change)

    def test_duplicate(self):
        self.assertTrue(problems([GOOD, GOOD]))

    def test_not_array(self):
        self.assertTrue(problems({}))


if __name__ == "__main__":
    unittest.main()
