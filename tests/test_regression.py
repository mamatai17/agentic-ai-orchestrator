import json
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from src.server import app

client = TestClient(app)
GOLDEN = Path("src/eval/golden.jsonl")

def load_golden():
    items = []
    for line in GOLDEN.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        items.append(json.loads(line))
    return items

@pytest.mark.parametrize("item", load_golden())
def test_golden_case(item):
    r = client.post("/run", json={"query": item["query"]})
    assert r.status_code == 200
    data = r.json()

    text = data["final_answer"]
    for s in item["must_contain"]:
        assert s in text, f"Missing '{s}' for query: {item['query']}"

    tools = [t["tool"] for t in data["tool_trace"] if t["ok"]]
    for tool in item["must_have_tools"]:
        assert tool in tools, f"Expected tool '{tool}' for query: {item['query']}"
