"""Examiner · 시험관: 시험을 내고, 틀린 이유로 약점을 진단한다.

흐름
1) 범위 고르기: 약점 위주(Tutor에서 헷갈린 개념) / 내 커리큘럼 / 직접 고르기
2) 출제: AI가 오개념 지도를 바탕으로 '오답마다 그 오답을 고르게 만드는 오해'를 붙여 문제를 만든다.
   → 형식 검사(보기 4개, 정답 1개, 개념 ID) 통과 못 하면 문제은행으로 대체.
3) 채점: 코드가 정답 번호로 채점(AI 없음 → 틀릴 일 없음).
4) 분석: AI가 오답들의 '고른 이유'를 묶어 약점·오답노트·복습 순서를 만든다.
   → 실패하면 같은 재료(오답별 오해 설명)로 코드가 규칙대로 만든다.
"""
from __future__ import annotations

import json

from core import data, llm

N_QUESTIONS = 5

GEN_SYSTEM = """너는 대학생용 AI 학습 서비스 '네잎클로버'의 시험관(Examiner)이야.
주어진 개념들로 4지선다 문제를 만든다.
규칙
1. 문제 수는 n개. 여러 개념이 있으면 고르게 나눈다.
2. 각 문제는 개념의 핵심(key_idea)을 이해했는지 확인해야 한다. 용어 암기보다 '왜/그러면 어떻게 되나'를 묻는다.
3. 오답 보기는 misconceptions(흔한 오해)를 가진 학생이 고를 법하게 만든다. why_wrong에 오답 번호별로 '이 오답을 고른 사람이 가진 오해'를 한 문장으로 쓴다.
4. 정답은 하나. answer는 0부터 센 번호. 정답 위치는 문제마다 섞는다.
5. explain: 정답 해설 1~2문장. 사실과 다른 내용을 쓰지 않는다. 숫자 계산이 있으면 정확히 계산한다.
6. 친근한 존댓말, 문제는 2문장 이내.
출력은 지정한 JSON만."""

GEN_SCHEMA = {
    "type": "object",
    "properties": {
        "questions": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "concept": {"type": "string"},
                    "stem": {"type": "string"},
                    "options": {"type": "array", "items": {"type": "string"}},
                    "answer": {"type": "integer"},
                    "explain": {"type": "string"},
                    "why_wrong": {"type": "object", "additionalProperties": {"type": "string"}},
                },
                "required": ["concept", "stem", "options", "answer", "explain", "why_wrong"],
            },
        }
    },
    "required": ["questions"],
}

ANALYZE_SYSTEM = """너는 대학생용 AI 학습 서비스 '네잎클로버'의 시험관(Examiner)이야.
학생의 시험 결과를 보고, 점수보다 '왜 틀렸는지'의 패턴으로 약점을 진단한다.
규칙
1. weaknesses: 약한 개념을 약한 순서대로. diagnosis는 학생이 고른 오답의 공통된 오해를 짚는 한 문장.
   Tutor 기록(tutor_history)에서도 헷갈렸던 개념이면 그 사실을 언급한다.
2. wrong_notes: 틀린 문제마다 why_wrong(왜 그 답을 골랐을지)과 key_point(다음에 기억할 한 줄).
3. review_order: 복습 순서. 선수 개념(prereq)이 약하면 그것부터. action은 tutor / roommate / resource 중 하나와 무엇을 할지 한 문장.
4. headline: 결과를 한 문장으로. 점수만 말하지 말고 약점 패턴을 말한다. 다 맞았으면 다음 단계를 제안한다.
5. 근거 없는 칭찬이나 겁주기 없이, 친근한 존댓말.
출력은 지정한 JSON만."""

ANALYZE_SCHEMA = {
    "type": "object",
    "properties": {
        "headline": {"type": "string"},
        "weaknesses": {"type": "array", "items": {"type": "object", "properties": {
            "concept_id": {"type": "string"}, "diagnosis": {"type": "string"}}, "required": ["concept_id", "diagnosis"]}},
        "wrong_notes": {"type": "array", "items": {"type": "object", "properties": {
            "qid": {"type": "string"}, "why_wrong": {"type": "string"}, "key_point": {"type": "string"}},
            "required": ["qid", "why_wrong", "key_point"]}},
        "review_order": {"type": "array", "items": {"type": "object", "properties": {
            "concept_id": {"type": "string"}, "action": {"type": "string"}, "role": {"type": "string"}},
            "required": ["concept_id", "action", "role"]}},
    },
    "required": ["headline", "weaknesses", "wrong_notes", "review_order"],
}


def bank() -> list[dict]:
    return data.question_bank()["questions"]


# ---------------------------------------------------------------- 범위

def weak_from_tutor() -> list[str]:
    import streamlit as st
    out = []
    for cid, statuses in (st.session_state.get("tutor_results") or {}).items():
        if any(s in ("misconception", "partial", "corrected") for s in statuses.values()):
            out.append(cid)
    return out


def curriculum_concepts(curriculum: dict | None, weeks: int = 2) -> list[str]:
    if not curriculum:
        return []
    out = []
    for w in curriculum["plan"]["weeks"][:weeks]:
        out += [c for c in w.get("concept_ids", []) if c not in out]
    return out


# ---------------------------------------------------------------- 출제

def _valid_question(q: dict, allowed: set[str]) -> bool:
    try:
        return (q["concept"] in allowed and isinstance(q["stem"], str) and q["stem"].strip()
                and isinstance(q["options"], list) and len(q["options"]) == 4
                and len(set(o.strip() for o in q["options"])) == 4
                and isinstance(q["answer"], int) and 0 <= q["answer"] < 4 and q.get("explain"))
    except (KeyError, TypeError):
        return False


def from_bank(concept_ids: list[str], n: int = N_QUESTIONS) -> list[dict]:
    # 고른 개념의 문제가 n개보다 적으면, 선수 개념 문제로 채운다(기초부터 확인)
    cmap = data.concept_by_id()
    ids = list(concept_ids)
    if sum(q["concept"] in ids for q in bank()) < n:
        for cid in concept_ids:
            for p in cmap[cid]["prereq"]:
                if p not in ids:
                    ids.append(p)
    concept_ids = ids
    pools = {cid: [q for q in bank() if q["concept"] == cid] for cid in concept_ids}
    out: list[dict] = []
    while len(out) < n and any(pools.values()):
        for cid in concept_ids:
            if pools[cid] and len(out) < n:
                out.append(dict(pools[cid].pop(0)))
    return out


def generate(concept_ids: list[str], n: int = N_QUESTIONS) -> dict:
    """반환: {"questions": [...], "source": "ai"|"bank", "error": str|None}"""
    maps = data.tutor_maps()["concepts"]
    cmap = data.concept_by_id()
    payload = {
        "n": n,
        "concepts": [{"id": c, "name": cmap[c]["name"], "key_idea": maps[c]["key_idea"],
                      "misconceptions": [m["belief"] for m in maps[c]["misconceptions"]]} for c in concept_ids],
        "example": {k: bank()[8][k] for k in ("stem", "options", "answer", "explain", "why_wrong")},
    }
    try:
        out = llm.generate_json(call_id="examiner.generate", system=GEN_SYSTEM,
                                prompt=json.dumps(payload, ensure_ascii=False), schema=GEN_SCHEMA, temperature=0.7)
        qs = [q for q in out.get("questions", []) if _valid_question(q, set(concept_ids))]
        if len(qs) >= min(n, 3):
            for i, q in enumerate(qs[:n]):
                q["id"] = f"AI{i + 1}"
                q["why_wrong"] = {str(k): v for k, v in (q.get("why_wrong") or {}).items()}
            return {"questions": qs[:n], "source": "ai", "error": None}
        err = f"쓸 수 있는 문제가 {len(qs)}개뿐이라 문제은행을 썼어요."
    except llm.LLMError as e:
        err = str(e)
    except Exception as e:
        err = f"형식 오류: {e}"
    return {"questions": from_bank(concept_ids, n), "source": "bank", "error": err}


# ---------------------------------------------------------------- 채점 (코드)

def grade(questions: list[dict], answers: dict[str, int | None]) -> dict:
    rows = []
    for q in questions:
        a = answers.get(q["id"])
        rows.append({"q": q, "chosen": a, "correct": a == q["answer"]})
    by_concept: dict[str, list[bool]] = {}
    for r in rows:
        by_concept.setdefault(r["q"]["concept"], []).append(r["correct"])
    acc = {c: sum(v) / len(v) for c, v in by_concept.items()}
    return {"rows": rows, "score": sum(r["correct"] for r in rows), "total": len(rows), "accuracy": acc,
            "counts": {c: (sum(v), len(v)) for c, v in by_concept.items()}}


# ---------------------------------------------------------------- 분석

def _wrong_reason(q: dict, chosen: int | None) -> str:
    if chosen is None:
        return "답을 고르지 않았어요."
    return (q.get("why_wrong") or {}).get(str(chosen)) or "정답과 다른 보기를 골랐어요."


def rule_analysis(graded: dict, tutor_weak: list[str]) -> dict:
    cmap = data.concept_by_id()
    maps = data.tutor_maps()["concepts"]
    wrong = [r for r in graded["rows"] if not r["correct"]]
    weak = sorted([c for c, a in graded["accuracy"].items() if a < 1.0],
                  key=lambda c: (graded["accuracy"][c], int(c[1:])))
    weaknesses = []
    for c in weak:
        reasons = [_wrong_reason(r["q"], r["chosen"]) for r in wrong if r["q"]["concept"] == c]
        d = reasons[0] if reasons else "이 개념에서 틀린 문제가 있어요."
        if c in tutor_weak:
            d += " Tutor 문답에서도 헷갈렸던 개념이에요."
        weaknesses.append({"concept_id": c, "diagnosis": d})
    notes = [{"qid": r["q"]["id"], "why_wrong": _wrong_reason(r["q"], r["chosen"]),
              "key_point": r["q"]["explain"]} for r in wrong]
    # 복습 순서: 선수 개념이 약하면 먼저
    order = sorted(weak, key=lambda c: (0 if any(c in cmap[w]["prereq"] for w in weak) else 1,
                                        graded["accuracy"][c], int(c[1:])))
    review = []
    for c in order:
        if c in tutor_weak:
            review.append({"concept_id": c, "role": "roommate",
                           "action": f"Tutor에 이어 또 헷갈렸어요. Roommate에게 '{cmap[c]['name']}'을 내 관심사로 비유해 달라고 해 보세요."})
        else:
            review.append({"concept_id": c, "role": "tutor",
                           "action": f"Tutor에게 '{maps[c]['suggested_questions'][0]}'라고 물어 문답 3번 해 보세요."})
    if not weak:
        headline = f"{graded['total']}문제를 모두 맞혔어요! 다음 주차 개념으로 넘어가도 좋아요."
    else:
        names = ", ".join(cmap[c]["name"] for c in weak[:2])
        headline = f"{graded['total']}문제 중 {graded['score']}개 정답. 특히 '{names}'에서 같은 유형의 오해가 보여요."
    return {"headline": headline, "weaknesses": weaknesses, "wrong_notes": notes, "review_order": review}


def analyze(graded: dict, tutor_weak: list[str]) -> dict:
    """반환: {"analysis": dict, "source": "ai"|"rule", "error": str|None}"""
    cmap = data.concept_by_id()
    wrong = [r for r in graded["rows"] if not r["correct"]]
    if not wrong:
        return {"analysis": rule_analysis(graded, tutor_weak), "source": "rule", "error": None}
    payload = {
        "results": [{"qid": r["q"]["id"], "concept_id": r["q"]["concept"], "concept": cmap[r["q"]["concept"]]["name"],
                     "stem": r["q"]["stem"], "chosen": None if r["chosen"] is None else r["q"]["options"][r["chosen"]],
                     "correct_answer": r["q"]["options"][r["q"]["answer"]], "is_correct": r["correct"],
                     "known_misconception_for_choice": None if r["correct"] else _wrong_reason(r["q"], r["chosen"])}
                    for r in graded["rows"]],
        "accuracy_by_concept": graded["accuracy"],
        "prereq": {c: cmap[c]["prereq"] for c in graded["accuracy"]},
        "tutor_history": tutor_weak,
    }
    try:
        out = llm.generate_json(call_id="examiner.analyze", system=ANALYZE_SYSTEM,
                                prompt=json.dumps(payload, ensure_ascii=False), schema=ANALYZE_SCHEMA, temperature=0.4)
        ids = set(graded["accuracy"])
        wrong_ids = {r["q"]["id"] for r in wrong}
        ok = (out.get("headline") and all(w.get("concept_id") in ids for w in out.get("weaknesses", []))
              and all(n.get("qid") in wrong_ids for n in out.get("wrong_notes", []))
              and all(x.get("concept_id") in ids for x in out.get("review_order", [])))
        if ok:
            # 오답노트가 빠진 문제는 규칙 결과로 채운다
            have = {n["qid"] for n in out["wrong_notes"]}
            rule = rule_analysis(graded, tutor_weak)
            out["wrong_notes"] += [n for n in rule["wrong_notes"] if n["qid"] not in have]
            return {"analysis": out, "source": "ai", "error": None}
        err = "AI 분석이 검사(개념·문제 ID)에 걸려 규칙 분석을 썼어요."
    except llm.LLMError as e:
        err = str(e)
    except Exception as e:
        err = f"형식 오류: {e}"
    return {"analysis": rule_analysis(graded, tutor_weak), "source": "rule", "error": err}


def takehome_prompt(concept_names: list[str]) -> str:
    return f"""너는 내 시험관이야. 내가 공부한 범위: {', '.join(concept_names)}

[1단계: 출제]
- 4지선다 5문제를 내 줘. 용어 암기보다 '왜 그런지, 그러면 어떻게 되는지'를 묻는 문제로.
- 오답 보기는 흔한 오해를 가진 사람이 고를 법하게 만들어 줘.
- 정답은 내가 답을 다 낼 때까지 알려 주지 마.

[2단계: 분석] 내가 답을 내면
- 점수보다 '내가 왜 그 오답을 골랐을지'의 공통 패턴으로 약점을 진단해 줘.
- 틀린 문제마다 오답노트(내가 가진 오해 / 다음에 기억할 한 줄)를 만들어 줘.
- 복습 순서를 정해 줘. 기초 개념이 약하면 그것부터."""
