import unittest, tempfile, os, json, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest.mock import patch
from fastapi.testclient import TestClient
from app import app, inspect_code, local_ai
from knowledge import retrieve

class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.env=patch.dict(os.environ,{"CODELENS_DB":os.path.join(self.temp.name,"review.db")})
        self.env.start(); self.client=TestClient(app,base_url='http://127.0.0.1')
    def tearDown(self):self.env.stop();self.temp.cleanup()
    def test_health_and_assets(self):
        self.assertEqual(self.client.get("/api/health").json()["version"],"2.0")
        for filename in ("/","/style.css","/app.js"):self.assertEqual(self.client.get(filename).status_code,200)
    def test_invalid_input(self):
        for code in ("","x"*30001):self.assertEqual(self.client.post("/api/review",json={"code":code}).status_code,422)
    def test_ml_retrieval(self):
        matches=retrieve("def add(item, cache=[]):\n    cache.append(item)\n    return cache")
        self.assertEqual(matches[0]["category"],"Mutable default")
    def test_privacy_and_delete(self):
        r=self.client.post("/api/review",json={"code":"# private-source-not-stored\ndef f():\n    return 7","save_report":True,"label":"demo"})
        self.assertEqual(r.status_code,200)
        item=self.client.get("/api/history").json()[0];self.assertNotIn("private-source-not-stored",json.dumps(item));self.assertNotIn("code",item)
        self.assertEqual(self.client.delete("/api/history/"+str(item["id"])).status_code,200)
        self.assertEqual(self.client.get("/api/history").json(),[])
        self.assertEqual(self.client.delete("/api/history/"+str(item["id"])).status_code,404)
    def test_no_history_by_default(self):
        self.client.post("/api/review",json={"code":"print(1)"})
        self.assertEqual(self.client.get("/api/history").json(),[])
    def test_local_ai_protocol(self):
        class Response:
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def read(self,n):return b'{"response":"Example local model feedback"}'
        with patch("urllib.request.urlopen",return_value=Response()) as request:
            data=self.client.post("/api/review",json={"code":"print(1)","use_ai":True}).json()
            self.assertEqual(data["ai_review"],"Example local model feedback")
            self.assertEqual(request.call_args.args[0].full_url,"http://127.0.0.1:11434/api/generate")
        with patch("urllib.request.urlopen",side_effect=OSError("offline")):
            data=self.client.post("/api/review",json={"code":"print(1)","use_ai":True}).json()
            self.assertIsNone(data["ai_review"]);self.assertIn("unavailable",data["ai_status"])
    def test_local_ai_real_http_transport(self):
        received=[]
        class LocalModelStub(BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def do_POST(self):
                received.append((self.path,json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
                self.send_response(200);self.send_header("Content-Type","application/json");self.end_headers()
                self.wfile.write(b'{"response":"Transport test feedback"}')
        server=HTTPServer(("127.0.0.1",0),LocalModelStub)
        worker=threading.Thread(target=server.serve_forever,daemon=True);worker.start()
        try:
            data,status=local_ai("print(7)",inspect_code("print(7)"),"test-model",f"http://127.0.0.1:{server.server_port}")
            self.assertEqual(data,"Transport test feedback");self.assertEqual(received[0][0],"/api/generate")
            self.assertEqual(received[0][1]["model"],"test-model");self.assertIn("print(7)",received[0][1]["prompt"])
        finally:server.shutdown();server.server_close();worker.join()
    def test_sql_and_annassign(self):
        d=inspect_code("password: str = 'secret'\nc.execute(f'SELECT {name}')")
        self.assertEqual({f["rule"] for f in d["findings"]},{"sql_interpolation","secret"})
    def test_create_valid_template(self):
        data=inspect_code("def f(a):\n    return a\nclass C:\n    def method(self):pass")
        compile(data["test_template"],"<test>","exec")
        self.assertNotIn("test_method",data["test_template"])

if __name__=="__main__":unittest.main()
