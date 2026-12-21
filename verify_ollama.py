"""Verify real local Ollama transport and optional CodeLens app integration."""
from __future__ import annotations
import json
import sys
import urllib.error
import urllib.request
MODEL="qwen2.5-coder:1.5b"
SAMPLE="def collect(value, items=[]):\n    items.append(value)\n    return items"

def request(url,payload=None,timeout=180):
    data=json.dumps(payload).encode() if payload is not None else None
    req=urllib.request.Request(url,data=data,headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=timeout) as response:
        return json.loads(response.read(2_000_000))

def verify():
    model=MODEL
    print("Checking local Ollama model (no cloud API)...",flush=True)
    try:
        value=request("http://127.0.0.1:11434/api/generate",{"model":model,"prompt":"Identify the mutable default argument issue in this Python function without executing it:\n"+SAMPLE,"stream":False,"options":{"num_predict":160}})
        if not isinstance(value.get("response"),str) or not value["response"].strip():
            raise RuntimeError("Model returned no text")
    except Exception as exc:
        print("LOCAL MODEL TEST FAILED:",exc);return 1
    print("PASS: actual local inference returned nonempty text.")
    try:
        health=request("http://127.0.0.1:8001/api/health",timeout=3)
    except (OSError,ValueError):
        print("CodeLens server is not currently running. Start CodeLens and rerun to verify its full AI integration.")
        return 2
    try:
        value=request("http://127.0.0.1:8001/api/review",{"code":SAMPLE,"use_ai":True,"model":model,"save_report":False,"label":"Local integration check"})
        if not isinstance(value.get("ai_review"),str) or not value["ai_review"].strip():
            raise RuntimeError(value.get("ai_status","No generated review"))
        if not value.get("findings"):
            raise RuntimeError("Expected at least one static finding")
        print("PASS: CodeLens returned static findings and actual local model feedback.")
        print("Human review is still needed to assess the correctness of model suggestions.")
        return 0
    except Exception as exc:
        print("CODELENS MODEL INTEGRATION FAILED:",exc);return 1

if __name__=="__main__":sys.exit(verify())
