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


# 기능별로 지울 세션 값: (정확한 키, 키 접두어)
RESET_KEYS = {
    "quick": ([], ("qc_",)),
    "advisor": (["profile", "curriculum", "curriculum_generic", "view_advisor"], ("adv_", "gadv_")),
    "librarian": (["librarian_done", "lib_log", "lib_dom", "lib_bundle", "lib_chain_next", "view_librarian"], ("lib_",)),
    "tutor": (["tutor_results", "tutor_prefill", "gtut", "gtut_done", "gtut_started", "view_tutor"], ("tut_", "gtut")),
    "examiner": (["examiner_results", "examiner_notes", "examiner_weak", "view_examiner"], ("ex_", "gex_")),
    "roommate": (["roommate_done", "roommate_prefill", "view_roommate"], ("rm_", "grm_")),
    "takehome": (["setting_cards"], ("th_",)),
}


def reset(roles: list[str] | None = None) -> None:
    """roles=None이면 전체 초기화(다음 사람). 역할을 지우면 그 역할의 가져가기 카드도 함께 지운다.
    시연 모드·AI 응답 기록(llm_log)은 남긴다(리허설 녹화를 잃지 않게)."""
    ss = st.session_state
    targets = list(RESET_KEYS) if roles is None else [r for r in roles if r in RESET_KEYS]
    if roles is None:   # 다음 사람: 설문 입력·고른 주제도 비운다
        for k in [k for k in ss.keys() if k.startswith("fb_") or k in ("topic_key", "topic_custom", "_last_cat")]:
            del ss[k]
    for r in targets:
        keys, prefixes = RESET_KEYS[r]
        for k in list(ss.keys()):
            if k in keys or k.startswith(prefixes):
                del ss[k]
    if roles is not None and "setting_cards" in ss:
        ss.setting_cards = [c for c in ss.setting_cards if c["role"] not in targets]
    init()
