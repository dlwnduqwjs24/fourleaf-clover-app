"""Advisor ① 면담관: 필요한 정보 칸(slot)을 채우는 질문을 스스로 만든다.

흐름
1) 첫 질문(목적)은 고정 → 시작이 항상 안정적이고 AI 호출 1회를 아낀다.
2) 사용자가 답하면, 그 답은 코드가 먼저 해당 칸에 정리해 넣는다(결정적 처리).
3) AI는 (a) 답에서 다른 칸까지 읽어내고 (b) 다음 꼬리 질문을 만든다.
4) '끝낼지'는 코드가 최종 판정한다: 필수 칸이 비면 계속, 최대 질문 수에 닿으면 무조건 끝.
5) AI가 실패하면 비어 있는 칸의 고정 질문으로 대체한다.
"""
from __future__ import annotations

import json
import re

from core import data, llm

DONT_KNOW = "잘 모르겠어요"

DEFAULTS = {
    "goal": "주식·투자 뉴스를 이해하고 싶어요",
    "known_terms": [],
    "weekly_hours": 2,
    "weeks": 4,
    "style": ["보기 (영상·그림)"],
}

SYSTEM = """너는 대학생용 AI 학습 서비스 '네잎클로버'의 지도교수(Advisor) 중 '면담관'이야.
학생이 공부하려는 주제: {topic}
너의 일: 맞춤형 커리큘럼에 필요한 정보 칸(slot)을 채우기 위해, 학생에게 한 번에 질문 하나씩 하는 것.

규칙
1. 질문은 한 번에 하나만 한다.
2. 이미 채워진 칸은 다시 묻지 않는다. 필수(required) 칸이 비어 있으면 그것부터 묻는다.
3. 직전 답변을 근거로 '꼬리 질문'을 만든다. 특히 목적(goal)이 정해지면, 그 목적 안에서 무엇이 궁금한지(focus)를 구체적인 장면으로 묻는다.
   예) 목적이 '주식 뉴스 이해' → "금리 결정 뉴스, 환율 급등 뉴스, 물가 발표 중 무엇을 볼 때 가장 답답한가요?"
   예) 목적이 '시험 준비' → "시험까지 몇 주 남았고, 범위에 환율이 들어가나요?"
4. 수준(known_terms)을 물을 때는 '얼마나 아세요?' 같은 자기평가를 쓰지 않는다. '친구에게 설명할 수 있는 용어'를 고르게 한다.
5. 선택지(options)는 2~5개, 짧고 구체적으로. '잘 모르겠어요'와 '직접 입력'은 화면이 따로 제공하므로 넣지 않는다.
6. why: 이 질문을 하는 이유를 학생에게 한 문장(40자 안팎)으로. 친근한 존댓말.
7. slots_update: 학생의 지금까지 답변에서 확실히 읽어낼 수 있는 칸만 채운다. 추측하지 않는다.
   weekly_hours는 숫자(시간), weeks는 정수(2~8), known_terms·style·avoid는 문자열 배열.
8. 필수 칸이 모두 채워졌고 더 물을 가치가 없으면 done=true.
출력은 지정한 JSON만."""

SCHEMA = {
    "type": "object",
    "properties": {
        "slots_update": {
            "type": "object",
            "properties": {
                "goal": {"type": "string"},
                "known_terms": {"type": "array", "items": {"type": "string"}},
                "weekly_hours": {"type": "number"},
                "weeks": {"type": "integer"},
                "style": {"type": "array", "items": {"type": "string"}},
                "focus": {"type": "string"},
                "avoid": {"type": "array", "items": {"type": "string"}},
            },
        },
        "done": {"type": "boolean"},
        "next": {
            "type": "object",
            "properties": {
                "target_slot": {"type": "string"},
                "question": {"type": "string"},
                "why": {"type": "string"},
                "options": {"type": "array", "items": {"type": "string"}},
                "multi": {"type": "boolean"},
            },
            "required": ["target_slot", "question", "why", "options", "multi"],
        },
    },
    "required": ["slots_update", "done", "next"],
}


def slot_defs() -> list[dict]:
    return data.advisor_slots()["slots"]


def slot_keys() -> list[str]:
    return [s["key"] for s in slot_defs()]


def max_questions() -> int:
    return data.advisor_slots()["max_questions"]


def fallback_question(slot_key: str) -> dict:
    s = next(s for s in slot_defs() if s["key"] == slot_key)
    fb = s["fallback"]
    return {"target_slot": slot_key, "question": fb["question"], "why": fb["why"],
            "options": list(fb["options"]), "multi": fb["multi"], "source": "fixed"}


def first_question() -> dict:
    return fallback_question("goal")


# ---------- 답변을 칸에 정리 (코드가 하는 결정적 처리) ----------

def _first_number(text: str):
    m = re.search(r"\d+(\.\d+)?", text or "")
    return float(m.group()) if m else None


def normalize(slot: str, answer) -> object:
    """answer: str 또는 list[str]. 해석할 수 없으면 None."""
    if answer == DONT_KNOW or answer == [DONT_KNOW]:
        return DONT_KNOW
    if slot == "weekly_hours":
        n = _first_number(answer if isinstance(answer, str) else " ".join(answer))
        return n if n and 0 < n <= 40 else None
    if slot == "weeks":
        n = _first_number(answer if isinstance(answer, str) else " ".join(answer))
        return int(min(max(n, 2), 8)) if n else None
    if slot in ("known_terms", "style", "avoid"):
        items = answer if isinstance(answer, list) else [a.strip() for a in re.split(r"[,/·]", answer) if a.strip()]
        items = [i for i in items if i not in ("하나도 자신 없어요", "딱히 없어요", "없음")]
        return items
    text = answer if isinstance(answer, str) else ", ".join(answer)
    return text.strip() or None


def apply_answer(profile: dict, question: dict, answer) -> dict:
    p = dict(profile)
    v = normalize(question["target_slot"], answer)
    if v is not None:
        p[question["target_slot"]] = v
    return p


def missing_required(profile: dict) -> list[str]:
    return [s["key"] for s in slot_defs() if s["required"] and s["key"] not in profile]


def finalize(profile: dict) -> tuple[dict, list[str]]:
    """비었거나 '잘 모르겠어요'인 필수 칸을 기본값으로 채운다. (기본값을 쓴 칸 목록도 반환)"""
    p = dict(profile)
    defaulted = []
    for key, val in DEFAULTS.items():
        if key not in p or p[key] == DONT_KNOW:
            p[key] = val
            defaulted.append(key)
    for key in ("focus", "avoid"):
        if p.get(key) == DONT_KNOW:
            p.pop(key)
    return p, defaulted


# ---------- 다음 질문 결정 ----------

def _merge_ai_slots(profile: dict, update: dict, protected: str) -> dict:
    p = dict(profile)
    for k, v in (update or {}).items():
        if k not in slot_keys() or v in (None, "", []):
            continue
        if k == protected and k in p:  # 방금 답한 칸은 코드 해석을 우선
            continue
        if k in p and p[k] != DONT_KNOW:  # 이미 채운 칸은 덮어쓰지 않음
            continue
        if k == "weeks":
            try:
                v = int(min(max(int(v), 2), 8))
            except (TypeError, ValueError):
                continue
        if k == "weekly_hours":
            try:
                v = float(v)
            except (TypeError, ValueError):
                continue
        p[k] = v
    return p


def _valid_ai_question(q: dict, profile: dict) -> bool:
    if not q or q.get("target_slot") not in slot_keys():
        return False
    if q["target_slot"] in profile and profile[q["target_slot"]] != DONT_KNOW:
        return False
    if not q.get("question") or not isinstance(q.get("options"), list) or len(q["options"]) < 2:
        return False
    return True


def _rule_next(profile: dict, asked: int) -> dict | None:
    miss = missing_required(profile)
    if miss:
        return fallback_question(miss[0])
    if "focus" not in profile and asked < max_questions():
        return fallback_question("focus")
    return None


def next_step(profile: dict, history: list[dict], last_question: dict, last_answer) -> dict:
    """반환: {"profile": dict, "next": question|None, "ai_used": bool, "ai_error": str|None}"""
    asked = len(history)
    profile = apply_answer(profile, last_question, last_answer)

    if asked >= max_questions():
        return {"profile": profile, "next": None, "ai_used": False, "ai_error": None}

    ai_q, ai_done, ai_error, ai_used = None, False, None, False
    # 키가 없으면 llm이 LLMError를 던지고 → 고정 질문(대체 경로)으로 간다
    if True:
        try:
            topic = data.topic()["title"]
            slots_desc = [{"key": s["key"], "label": s["label"], "required": s["required"],
                           "description": s["description"]} for s in slot_defs()]
            prompt = json.dumps({
                "slots": slots_desc,
                "filled": profile,
                "history": [{"q": h["question"], "slot": h["target_slot"], "a": h["answer"]} for h in history],
                "questions_asked": asked,
                "max_questions": max_questions(),
            }, ensure_ascii=False)
            out = llm.generate_json(
                call_id=f"advisor.interview.{asked}",
                system=SYSTEM.format(topic=topic),
                prompt=prompt,
                schema=SCHEMA,
                temperature=0.6,
                fast=True,
            )
            ai_used = True
            profile = _merge_ai_slots(profile, out.get("slots_update"), protected=last_question["target_slot"])
            ai_done = bool(out.get("done"))
            q = out.get("next") or {}
            if _valid_ai_question(q, profile):
                ai_q = {**q, "options": [o for o in q["options"] if o != DONT_KNOW][:5], "source": "ai"}
        except llm.LLMError as e:
            ai_error = str(e)
        except Exception as e:  # 예상 못 한 형식
            ai_error = f"형식 오류: {e}"

    miss = missing_required(profile)
    if not miss and (ai_done or ai_q is None):
        nxt = None if ai_done else _rule_next(profile, asked)
    elif ai_q is not None and (not miss or ai_q["target_slot"] in miss or asked < max_questions() - len(miss)):
        nxt = ai_q
    else:
        nxt = _rule_next(profile, asked)
    return {"profile": profile, "next": nxt, "ai_used": ai_used, "ai_error": ai_error}
