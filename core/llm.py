"""AI 호출을 한 곳에 모은 모듈.

- 모델 이름은 여기(또는 secrets의 GEMINI_MODELS)에서만 바꾼다.
- 앞 모델이 실패하면 다음 모델로 넘어간다.
- 모든 호출은 JSON으로 받고, 형식이 깨지면 LLMError를 던진다.
  → 호출하는 쪽은 반드시 대체 경로(fallback)를 갖고 있어야 한다.
- 시연 모드: 리허설 때 저장한 실제 응답을 재생할 수 있다(core/replay.py).
"""
from __future__ import annotations

import json
import os
import time

import streamlit as st

from core import replay

# 신규 프로젝트 권장 모델 순서 (Google AI Studio 모델 문서 기준, 2026-12 확인)
DEFAULT_MODELS = ["gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite"]


class LLMError(Exception):
    """AI 호출이 실패했거나 결과를 쓸 수 없을 때."""


def _secret(name: str, default=None):
    try:
        if name in st.secrets:
            return st.secrets[name]
    except Exception:  # secrets.toml이 아예 없을 때
        pass
    return os.environ.get(name, default)


def api_key() -> str | None:
    return _secret("GEMINI_API_KEY")


def models() -> list[str]:
    raw = _secret("GEMINI_MODELS")
    if raw:
        if isinstance(raw, str):
            return [m.strip() for m in raw.split(",") if m.strip()]
        return list(raw)
    return DEFAULT_MODELS


def is_available() -> bool:
    return bool(api_key())


def _parse_json(text: str) -> dict:
    text = (text or "").strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:]
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start != -1 and end > start:
            return json.loads(text[start : end + 1])
        raise


def generate_json(
    *,
    call_id: str,
    system: str,
    prompt: str,
    schema: dict | None = None,
    temperature: float = 0.5,
) -> dict:
    """JSON 응답을 dict로 돌려준다. 실패하면 LLMError.

    call_id: 시연 모드 재생/기록에 쓰는 이름 (예: "advisor.interview.2")
    """
    recorded = replay.lookup(call_id)
    if recorded is not None:
        return recorded

    key = api_key()
    if not key:
        raise LLMError("GEMINI_API_KEY가 설정되지 않았어요.")

    from google import genai
    from google.genai import types

    client = genai.Client(api_key=key)
    last_error: Exception | None = None
    for model in models():
        for attempt in range(2):  # 모델마다 한 번 재시도(일시적 오류 대비)
            try:
                config_kwargs = dict(
                    system_instruction=system,
                    temperature=temperature,
                    response_mime_type="application/json",
                )
                if schema:
                    config_kwargs["response_json_schema"] = schema
                resp = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(**config_kwargs),
                )
                data = _parse_json(resp.text)
                replay.record(call_id, data, model=model)
                return data
            except Exception as e:  # 네트워크, 한도 초과(429), 형식 오류 등
                last_error = e
                msg = str(e)
                if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
                    time.sleep(2 + attempt * 3)
                    continue
                if "404" in msg or "NOT_FOUND" in msg or "not found" in msg.lower():
                    break  # 이 모델은 없음 → 다음 모델
                continue
    raise LLMError(f"AI 호출 실패: {last_error}")
