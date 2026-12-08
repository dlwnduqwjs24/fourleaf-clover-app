"""시연 모드: 리허설에서 잘 나온 실제 AI 응답을 저장했다가 재생한다.

- 평소(실시간 모드): 모든 AI 응답이 세션에 기록된다 → 사이드바에서 JSON으로 내려받을 수 있다.
- 시연 모드: data/demo/recording.json 에 저장된 응답을 call_id 순서대로 재생한다.
  (기록에 없는 호출은 실시간으로 처리)
발표에서는 "안정성을 위해 리허설 응답을 재생한다"고 밝힌다.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import streamlit as st

RECORDING_PATH = Path(__file__).resolve().parent.parent / "data" / "demo" / "recording.json"


def _log() -> dict:
    return st.session_state.setdefault("llm_log", {})


def demo_mode() -> bool:
    return bool(st.session_state.get("demo_mode"))


@st.cache_data
def _load_recording() -> dict:
    if RECORDING_PATH.exists():
        return json.loads(RECORDING_PATH.read_text(encoding="utf-8")).get("calls", {})
    return {}


def has_recording() -> bool:
    return bool(_load_recording())


def lookup(call_id: str):
    if not demo_mode():
        return None
    item = _load_recording().get(call_id)
    return None if item is None else item.get("data")


def record(call_id: str, data: dict, model: str) -> None:
    _log()[call_id] = {"data": data, "model": model, "at": datetime.now().isoformat(timespec="seconds")}


def export_json() -> str:
    return json.dumps({"calls": _log()}, ensure_ascii=False, indent=2)
