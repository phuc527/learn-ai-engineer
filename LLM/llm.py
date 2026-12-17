"""Shared LLM client: Gemini if GEMINI_API_KEY is in .env, else local Ollama."""

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

if os.getenv("GEMINI_API_KEY"):
    MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
    VISION_MODEL = MODEL  # Gemini đọc được ảnh sẵn
    client = OpenAI(
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        api_key=os.environ["GEMINI_API_KEY"],
    )
else:
    MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")  # agent nhiều bước nên dùng qwen2.5:7b
    VISION_MODEL = "qwen2.5vl:3b"  # model local đọc được ảnh (ollama pull qwen2.5vl:3b)
    client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")


def ask(messages: list[dict], **kwargs) -> str:
    """One call, temperature 0 by default, returns the text."""
    kwargs.setdefault("temperature", 0)
    resp = client.chat.completions.create(model=MODEL, messages=messages, **kwargs)
    return resp.choices[0].message.content or ""
