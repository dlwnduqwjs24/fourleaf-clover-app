"""data/ 폴더의 JSON을 읽는 함수 모음 (한 번 읽으면 캐시)."""
from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@st.cache_data
def _load(name: str) -> dict:
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def site() -> dict:
    return _load("site.json")


def categories() -> list[dict]:
    """체험관 분야(개인 학습 · 시험 준비 · …)와 분야별 체험"""
    return _load("experiences.json")["categories"]


def category(key: str | None) -> dict | None:
    return next((c for c in categories() if c["key"] == key), None)


def experiences() -> list[dict]:
    """모든 체험을 한 줄로 (각 체험에 category 키를 붙여서)"""
    return [{**e, "category": c["key"]} for c in categories() for e in c["experiences"]]


def concepts() -> list[dict]:
    return _load("concepts.json")["concepts"]


def topic() -> dict:
    d = _load("concepts.json")
    return {"id": d["topic_id"], "title": d["topic_title"], "subtitle": d["topic_subtitle"]}


def concept_by_id() -> dict[str, dict]:
    return {c["id"]: c for c in concepts()}


def resources() -> list[dict]:
    return _load("resources.json")["resources"]


def internal_resources() -> list[dict]:
    return _load("resources.json")["internal"]


def all_resources_by_id() -> dict[str, dict]:
    return {r["id"]: r for r in resources() + internal_resources()}


def advisor_slots() -> dict:
    return _load("advisor_slots.json")


def roles() -> dict:
    return _load("roles.json")


def tutor_maps() -> dict:
    return _load("tutor_maps.json")


def question_bank() -> dict:
    return _load("question_bank.json")


def roommate_fallbacks() -> dict:
    return _load("roommate_analogies.json")
