"""세션 상태(한 사용자의 체험 기록). 로그인·DB 없이 브라우저 세션 안에서만 유지된다."""
from __future__ import annotations

from datetime import datetime

import streamlit as st


def init() -> None:
    ss = st.session_state
    ss.setdefault("demo_mode", False)
    ss.setdefault("profile", {})          # Advisor가 채운 '나' 정보
    ss.setdefault("curriculum", None)     # Advisor 결과
    ss.setdefault("setting_cards", [])    # 역할마다 쌓이는 '이 체험에 쓰인 설정' 카드


def add_setting_card(role: str, title: str, items: list[dict]) -> None:
    """items: [{"label": "면담관 프롬프트", "text": "..."}, ...]
    같은 역할의 카드는 최신 것으로 교체한다."""
    cards = [c for c in st.session_state.setting_cards if c["role"] != role]
    cards.append({
        "role": role,
        "title": title,
        "items": items,
        "created": datetime.now().strftime("%H:%M"),
    })
    st.session_state.setting_cards = cards


def reset_advisor() -> None:
    for k in list(st.session_state.keys()):
        if k.startswith("adv_"):
            del st.session_state[k]
    st.session_state.profile = {}
    st.session_state.curriculum = None


def weak_concepts() -> list[str]:
    """Examiner에서 약했던 개념 + Tutor에서 헷갈린 개념 (Roommate의 '헷갈렸던 개념' 표시용)"""
    out: list[str] = []
    for c in st.session_state.get("examiner_weak") or []:
        if c not in out:
            out.append(c)
    for cid, statuses in (st.session_state.get("tutor_results") or {}).items():
        if any(v in ("misconception", "partial", "corrected") for v in statuses.values()) and cid not in out:
            out.append(cid)
    return out
