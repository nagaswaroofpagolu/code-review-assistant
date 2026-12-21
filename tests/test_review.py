import unittest
from app import inspect_code, review, ReviewRequest

class ReviewTests(unittest.TestCase):
    def test_mutable_default_and_bare_except(self):
        data=inspect_code("def f(a=[]):\n    try:\n        return eval('1')\n    except:\n        return None")
        self.assertTrue(data["valid"])
        titles={f["title"] for f in data["findings"]}
        self.assertTrue({"Mutable default argument","Bare except","Dynamic code execution"} <= titles)
        self.assertIn("test_f_normal_and_edge_cases",data["test_template"])
    def test_syntax_error(self):
        self.assertFalse(inspect_code("def test(:")["valid"])
    def test_clean(self):
        self.assertEqual(inspect_code('def add(a,b):\n    """Add two numbers."""\n    return a+b')["findings"],[])
    def test_static_mode(self):
        result=review(ReviewRequest(code="print(1)"))
        self.assertIsNone(result["ai_review"])
    def test_source_not_executed(self):
        self.assertTrue(inspect_code("raise RuntimeError('not executed')")["valid"])

if __name__ == "__main__":
    unittest.main()
