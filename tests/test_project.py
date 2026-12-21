import unittest
from fastapi.testclient import TestClient
from app import app,patch_preview,inspect_code

class ProjectTests(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(app,base_url="http://127.0.0.1")
    def test_batch_aggregate_and_imports(self):
        files=[{"name":"main.py","code":"from helper import run\nx == None\n"},{"name":"helper.py","code":"def run():\n    return eval('3')\n"}]
        r=self.client.post("/api/project-review",json={"files":files})
        self.assertEqual(r.status_code,200);d=r.json()
        self.assertEqual(d["total_files"],2);self.assertEqual(d["valid_files"],2)
        self.assertEqual(d["local_imports"],[{"source":"main.py","target":"helper.py"}])
        self.assertEqual(d["severity_counts"]["high"],1)
        self.assertTrue(d["files"][0]["report"]["patch_available"])
    def test_duplicate_and_extension(self):
        for files in ([{"name":"a.py","code":"pass"}]*2,[{"name":"not.txt","code":"x"}]):
            self.assertEqual(self.client.post("/api/project-review",json={"files":files}).status_code,422)
    def test_patch_unicode_and_comments(self):
        original="α = None\nif α==None: # preserve\n    pass\nif None != α: pass\n"
        d=patch_preview(original)
        self.assertTrue(d["changed"]);self.assertIn("α is None: # preserve",d["code"]);self.assertIn("None is not α",d["code"]);self.assertEqual(len(d["edits"]),2)
        self.assertEqual(patch_preview(d["code"])["changed"],False)
    def test_patch_no_unsafe_chains(self):
        original="x == None == y\nprint('x==None')\n"
        self.assertEqual(patch_preview(original)["code"],original)
    def test_new_security_rules(self):
        d=inspect_code("import pickle, subprocess\npickle.loads(x)\nsubprocess.run(x,shell=True)")
        self.assertTrue({"shell_execution","unsafe_deserialization"}<={f["rule"] for f in d["findings"]})
