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
# 2026-12-12 점검(/diag): 3.8-flash는 MINIMAL 미지원·응답 18초·503 혼잡 → 빠르고 안정적인 3.6-flash를 먼저
DEFAULT_MODELS = ["gemini-3.6-flash", "gemini-3.5-flash-lite", "gemini-3.8-flash"]


# 최근 호출 기록(/diag에서 확인). 호출 이름·모델·걸린 시간만 남기고 내용은 남기지 않는다.
CALL_LOG: list[dict] = []


def _log(call_id: str, model: str, thinking, t0: float, status: str) -> None:
    CALL_LOG.append({"시각": time.strftime("%H:%M:%S"), "호출": call_id, "모델": model,
                     "생각": thinking or "기본", "걸린 시간": f"{time.time() - t0:.1f}초", "결과": status[:400]})
    del CALL_LOG[:-40]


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


def fast_models() -> list[str]:
    """주고받는 대화(면담 꼬리 질문·튜터 한 턴)처럼 빨라야 하는 호출용"""
    raw = _secret("GEMINI_FAST_MODELS")
    if raw:
        return [m.strip() for m in raw.split(",") if m.strip()] if isinstance(raw, str) else list(raw)
    return ["gemini-3.5-flash-lite", "gemini-3.6-flash"]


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
    fast: bool = False,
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

    # 시연에서 오래 기다리지 않게: 생각(thinking)은 최소로, 한 번에 최대 20초
    # 빠른 호출(꼬리 질문·튜터 한 턴·개념별 출제)은 더 짧게 끊고 준비된 내용으로 넘어간다
    # ⚠️ Gemini API는 10초보다 짧은 마감 시간을 거부한다(400 "Manually set deadline 9s is …", 12/14 발견) → 최소 10.5초
    timeout = int(_secret("GEMINI_FAST_TIMEOUT_MS", 12000)) if fast else int(_secret("GEMINI_TIMEOUT_MS", 20000))
    timeout = max(timeout, 10500)
    client = genai.Client(api_key=key, http_options=types.HttpOptions(timeout=timeout))
    level = str(_secret("GEMINI_THINKING", "MINIMAL")).upper()
    last_error: Exception | None = None
    for model in (fast_models() if fast else models()):
        thinking = level if level in ("MINIMAL", "LOW", "MEDIUM", "HIGH") else None
        for attempt in range(3):
            t0 = time.time()
            try:
                config_kwargs = dict(
                    system_instruction=system,
                    temperature=temperature,
                    response_mime_type="application/json",
                )
                if schema:
                    config_kwargs["response_json_schema"] = schema
                if thinking:
                    config_kwargs["thinking_config"] = types.ThinkingConfig(thinking_level=thinking)
                resp = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(**config_kwargs),
                )
                data = _parse_json(resp.text)
                _log(call_id, model, thinking, t0, "성공")
                replay.record(call_id, data, model=model)
                return data
            except Exception as e:  # 네트워크, 한도 초과(429), 형식 오류, 시간 초과 등
                last_error = e
                msg = str(e)
                _log(call_id, model, thinking, t0, "오류: " + msg)
                if thinking and "thinking" in msg.lower():
                    thinking = "LOW" if thinking == "MINIMAL" else None   # 이 모델이 그 설정을 안 받으면 낮춰서 다시
                    continue
                if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
                    if "PerDay" in msg or "per day" in msg.lower():
                        break   # 하루 한도 → 기다려도 소용없으니 바로 다음 모델(모델마다 한도가 따로)
                    if attempt == 0:
                        time.sleep(2)   # 분당 한도 → 잠깐 쉬고 한 번 더
                        continue
                if ("503" in msg or "UNAVAILABLE" in msg) and attempt == 0:   # 잠깐 붐빔 → 같은 모델로 한 번 더
                    time.sleep(0.6)
                    continue
                break  # 없는 모델(404)·시간 초과·그 밖의 오류 → 다음 모델로
    raise LLMError(f"AI 호출 실패: {last_error}")
