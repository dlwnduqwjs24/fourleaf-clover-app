"""Roommate · 룸메이트: 내 관심사로 비유해서, 오래 남게 설명한다.

출력 구조(일반 AI와의 차이): 비유 장면 → 비유 설명 → 연결표(비유 요소 ↔ 개념 요소) → 비유의 한계 → 한 줄 요약
- '한계'를 꼭 넣는다: 비유만 주면 잘못된 이해가 생길 수 있어서.
- 정확성: 개념의 key_idea와 어긋나지 않게 하라고 AI에게 기준을 준다.
- AI가 실패하면 팀이 직접 쓴 비유(data/roommate_analogies.json)로 대체하고, 없는 조합이면 가장 가까운 준비된 조합을 권한다.
"""
from __future__ import annotations

import json

from core import data, llm

SYSTEM = """너는 대학생용 AI 학습 서비스 '네잎클로버'의 룸메이트(Roommate)야. 학생과 전공은 다르지만 같은 방을 쓰는 친구처럼 말한다.
학생의 관심사 속 구체적인 장면에 빗대어 경제 개념을 설명한다.
규칙
1. scene: 학생의 관심사에서 누구나 떠올릴 수 있는 구체적인 장면 한 줄.
2. analogy: 그 장면으로 개념을 설명. 3~4문장. 마지막 문장에서 실제 개념으로 돌아와 연결한다.
3. mapping: 2~4개. 각 항목은 {"in_analogy": 비유(관심사) 속 요소, "in_concept": 그것에 해당하는 실제 개념 요소}.
   in_analogy에는 관심사 쪽 말(예: 골드, 패치)만, in_concept에는 개념 쪽 말(예: 금리 인상)만 쓴다.
4. limits: 비유가 안 맞는 지점 1~2개. 이 비유만 믿으면 생길 수 있는 오해를 막는다.
5. one_liner: 한 줄 요약(25자 안팎).
6. key_idea와 어긋나는 설명을 하지 않는다. 숫자를 쓰면 정확히 계산한다. 실존 인물·구단·브랜드 이름은 쓰지 않는다.
7. 학생이 질문을 함께 줬으면 그 질문에 답하는 방향으로 비유한다.
8. 친근한 반말 대신 친근한 존댓말. 전문 용어는 처음 한 번만 짧게 풀어 쓴다.
출력은 지정한 JSON만."""

SCHEMA = {
    "type": "object",
    "properties": {
        "scene": {"type": "string"},
        "analogy": {"type": "string"},
        "mapping": {"type": "array", "items": {"type": "object", "properties": {
            "in_analogy": {"type": "string"}, "in_concept": {"type": "string"}},
            "required": ["in_analogy", "in_concept"]}},
        "limits": {"type": "array", "items": {"type": "string"}},
        "one_liner": {"type": "string"},
    },
    "required": ["scene", "analogy", "mapping", "limits", "one_liner"],
}


def interests() -> list[str]:
    return data.roommate_fallbacks()["interests"]


def prepared(cid: str, interest: str) -> dict | None:
    return data.roommate_fallbacks()["items"].get(f"{cid}|{interest}")


def prepared_pairs() -> list[tuple[str, str]]:
    return [tuple(k.split("|")) for k in data.roommate_fallbacks()["items"]]


def normalize(out: dict) -> dict:
    """연결표를 [비유 속 요소, 실제 개념 요소] 쌍으로 맞춘다(AI는 이름 붙은 칸으로 받아 순서가 섞이지 않게)."""
    pairs = []
    for p in out.get("mapping") or []:
        if isinstance(p, dict):
            pairs.append([str(p.get("in_analogy", "")).strip(), str(p.get("in_concept", "")).strip()])
        elif isinstance(p, list):
            pairs.append(p)
    out["mapping"] = [p for p in pairs if len(p) == 2 and all(p)]
    return out


def _valid(out: dict) -> bool:
    out = normalize(out)
    m = out.get("mapping") or []
    return (bool(out.get("analogy")) and bool(out.get("limits")) and bool(out.get("one_liner"))
            and len(m) >= 2 and all(isinstance(p, list) and len(p) == 2 for p in m))


def explain(cid: str, interest: str, question: str = "") -> dict:
    """반환: {"result": dict|None, "source": "ai"|"prepared"|"none", "error": str|None, "suggest": [(cid, interest)]}"""
    c = data.concept_by_id()[cid]
    m = data.tutor_maps()["concepts"][cid]
    payload = {"concept": c["name"], "key_idea": m["key_idea"], "interest": interest,
               "student_question": question or None,
               "common_misconceptions": [x["belief"] for x in m["misconceptions"]]}
    err = None
    try:
        out = llm.generate_json(call_id=f"roommate.{cid}.{interest}", system=SYSTEM,
                                prompt=json.dumps(payload, ensure_ascii=False), schema=SCHEMA, temperature=0.8)
        if _valid(out):
            out["mapping"] = out["mapping"][:4]
            out["limits"] = out["limits"][:2]
            return {"result": out, "source": "ai", "error": None, "suggest": []}
        err = "AI 비유가 형식 검사(연결표·한계)에 걸렸어요."
    except llm.LLMError as e:
        err = str(e)
    except Exception as e:
        err = f"형식 오류: {e}"
    p = prepared(cid, interest)
    if p:
        return {"result": p, "source": "prepared", "error": err, "suggest": []}
    suggest = [pair for pair in prepared_pairs() if pair[0] == cid] or prepared_pairs()[:2]
    return {"result": None, "source": "none", "error": err, "suggest": suggest}


def takehome_prompt(concept_name: str, interest: str) -> str:
    return f"""너는 나와 전공이 다른 룸메이트야. 내가 공부하는 개념: '{concept_name}' / 내 관심사: '{interest}'

[요청]
1. 내 관심사 속 구체적인 장면 하나로 이 개념을 3~4문장으로 비유해 줘.
2. 비유 속 요소와 실제 개념 요소를 2~4쌍으로 연결해 줘.
3. 이 비유가 '안 맞는' 지점도 1~2개 짚어 줘. 비유만 믿으면 생길 오해를 막고 싶어.
4. 한 줄 요약으로 끝내 줘.
[규칙] 전문 용어는 처음 한 번만 짧게 풀어 줘. 틀린 내용으로 비유를 억지로 맞추지 마."""
