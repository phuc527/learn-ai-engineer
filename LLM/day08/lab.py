"""Day 8 — FastAPI web API for an LLM.
Self-test: python LLM/day08/lab.py --test      Server: python LLM/day08/lab.py  -> http://localhost:8000
"""

import json
import sys
from pathlib import Path
from typing import Literal

import openai
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # để import LLM/llm.py
from llm import MODEL, client  # noqa: E402

app = FastAPI(title="Day 8 AI API")
HERE = Path(__file__).parent


# ---------- Schemas (request / response) ----------
class TriageIn(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


class Ticket(BaseModel):
    category: Literal["billing", "bug", "feature_request", "other"]
    urgent: bool


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatIn(BaseModel):
    messages: list[Message] = Field(min_length=1, max_length=40)


SYSTEM = "You are a helpful assistant. Answer concisely. Always reply in the same language as the user."


# 1. GET /health -> {"status": "ok", "model": MODEL}
@app.get("/health")
def health() -> dict:
    return {"status": "ok", "model": MODEL}


# 2. POST /triage: body TriageIn -> trả Ticket (structured output Day 7)
#    LLM lỗi (openai.APIError) -> raise HTTPException(status_code=503, detail="AI service unavailable")
@app.post("/triage", response_model=Ticket)
def triage(body: TriageIn) -> Ticket:
    try:
        resp = client.chat.completions.create(
            model=MODEL,
            temperature=0,
            messages=[{"role": "system", "content": "Classify this customer support message."},
                      {"role": "user", "content": body.message}],
            response_format={"type": "json_schema",
                             "json_schema": {"name": "Ticket", "schema": Ticket.model_json_schema(), "strict": True}},
        )
    except openai.APIError:
        raise HTTPException(status_code=503, detail="AI service unavailable")
    return Ticket.model_validate_json(resp.choices[0].message.content)


# 3. POST /chat: stream câu trả lời dạng SSE
def sse(data: dict | str) -> str:
    return f"data: {json.dumps(data, ensure_ascii=False) if isinstance(data, dict) else data}\n\n"


@app.post("/chat")
def chat(body: ChatIn) -> StreamingResponse:
    messages = [{"role": "system", "content": SYSTEM}] + [m.model_dump() for m in body.messages]

    def events():
        try:
            resp = client.chat.completions.create(model=MODEL, messages=messages, stream=True)
            for chunk in resp:
                if chunk.choices and chunk.choices[0].delta.content:
                    yield sse({"delta": chunk.choices[0].delta.content})
        except openai.APIError:
            yield sse({"error": "AI service unavailable"})
        yield sse("[DONE]")

    return StreamingResponse(events(), media_type="text/event-stream")


# 4. GET / -> trả file index.html
@app.get("/")
def index() -> FileResponse:
    return FileResponse(HERE / "index.html")


def self_test() -> None:
    from fastapi.testclient import TestClient

    tc = TestClient(app)

    # 1
    r = tc.get("/health")
    assert r.status_code == 200 and r.json() == {"status": "ok", "model": MODEL}, r.text

    # 2: validate input tự động (FastAPI trả 422 khi body sai)
    assert tc.post("/triage", json={"message": ""}).status_code == 422
    assert tc.post("/triage", json={}).status_code == 422
    r = tc.post("/triage", json={"message": "The app crashes every time I click Save. Please fix urgently!"})
    print("2.", r.status_code, r.json())
    assert r.status_code == 200 and r.json()["category"] == "bug"

    # 3: đọc stream SSE
    with tc.stream("POST", "/chat", json={"messages": [{"role": "user", "content": "Say hello in 3 words."}]}) as r:
        assert r.headers["content-type"].startswith("text/event-stream")
        lines = [ln for ln in r.iter_lines() if ln.startswith("data: ")]
    deltas = [json.loads(ln[6:])["delta"] for ln in lines[:-1]]
    print("3.", len(deltas), "chunks:", "".join(deltas))
    assert lines[-1] == "data: [DONE]" and len(deltas) > 1
    assert tc.post("/chat", json={"messages": [{"role": "system", "content": "x"}]}).status_code == 422  # chặn role system từ client

    # 4
    r = tc.get("/")
    assert r.status_code == 200 and "<html" in r.text.lower()

    print("Day 8 done!")


if __name__ == "__main__":
    if "--test" in sys.argv:
        self_test()
    else:
        import uvicorn

        uvicorn.run(app, host="127.0.0.1", port=8000)
