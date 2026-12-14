"""Examiner · 시험관: 커리큘럼 주차별 시험 → 채점 → 오답·정리 노트.

흐름
1) 주차 고르기: Advisor 커리큘럼의 주차(없으면 기본 4주 커리큘럼). Tutor와는 별개로 동작한다.
2) 출제(20문항, 객관식 위주 + OX 일부): AI가 오개념 지도를 바탕으로 '오답 = 흔한 오해'가 되게 만든다.
   → 형식 검사를 통과한 문제만 쓰고, 모자란 만큼 문제은행에서 채운다(AI가 없으면 전부 문제은행).
3) 응시: 문제마다 '자신 없음' 표시와 메모, 맨 아래 자유 메모.
4) 채점: 코드가 정답 번호로 채점(AI 없음).
5) 노트: AI가 오답·헷갈림 표시·메모를 묶어 '오답 및 정리 노트'를 만든다. 실패하면 같은 재료로 규칙대로 만든다.
   ※ 노트의 최종 모습은 아직 정하는 중 → 지금은 틀(섹션 구조)만 잡아 둔다.
"""
from __future__ import annotations

import json

from core import data, llm

N_QUESTIONS = 20
N_OX = 4  # 20문항 중 OX 수 (나머지는 4지선다)
# 시험 길이: 부스에서는 짧게(기본), 제대로 볼 때는 전체
LENGTHS = {"short": {"n": 5, "ox": 1, "label": "짧게 · 5문항", "time": "약 3분"},
           "full": {"n": 20, "ox": 4, "label": "전체 · 20문항", "time": "약 15분"}}

DEFAULT_PROFILE = {
    "goal": "주식·투자 뉴스를 이해하고 싶어요", "known_terms": [], "weekly_hours": 2, "weeks": 4,
    "style": ["보기 (영상·그림)"], "focus": "금리 결정 뉴스가 나오면 주가가 왜 움직이는지",
}

GEN_SYSTEM = """너는 대학생용 AI 학습 서비스 '네잎클로버'의 시험관(Examiner)이야.
커리큘럼의 한 주차 범위로 시험 문제를 만든다.
규칙
1. 문제 수는 n개. 그중 ox개는 OX 문제(type "ox", options ["O","X"]), 나머지는 4지선다(type "mcq", options 4개).
2. 개념들에 고르게 나눈다. 용어 암기보다 '왜 그런지, 그러면 어떻게 되는지'를 묻는다. 같은 내용을 반복하지 않는다.
3. 오답 보기는 misconceptions(흔한 오해)를 가진 학생이 고를 법하게 만든다.
   why_wrong에 오답 번호(0부터)마다 '이 오답을 고른 사람이 가진 오해'를 한 문장으로 쓴다.
4. 정답은 하나. 오답은 어떤 관점으로 봐도 틀려야 한다(조건에 따라 맞을 수 있는 보기 금지).
   answer는 0부터 센 번호(OX는 O=0, X=1). 4지선다의 정답 위치는 문제마다 섞는다.
5. explain: 정답 해설 1~2문장. 사실과 다른 내용을 쓰지 않고, 숫자 계산은 정확히 한다.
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
                    "type": {"type": "string", "enum": ["mcq", "ox"]},
                    "stem": {"type": "string"},
                    "options": {"type": "array", "items": {"type": "string"}},
                    "answer": {"type": "integer"},
                    "explain": {"type": "string"},
                    "why_wrong": {"type": "object", "additionalProperties": {"type": "string"}},
                },
                "required": ["concept", "type", "stem", "options", "answer", "explain", "why_wrong"],
            },
        }
    },
    "required": ["questions"],
}

NOTE_SYSTEM = """너는 대학생용 AI 학습 서비스 '네잎클로버'의 시험관(Examiner)이야.
학생의 주차 시험 결과로 '오답 및 정리 노트'를 만든다. 점수보다 '왜 틀렸고 어디서 헷갈렸는지'에 집중한다.
규칙
1. headline: 결과를 한 문장으로. 약점 패턴을 말한다. 다 맞았으면 '자신 없음' 표시를 중심으로 말한다.
2. weaknesses: 약한 개념을 약한 순서대로. diagnosis는 학생이 고른 오답의 공통된 오해를 짚는 한 문장.
3. wrong_notes: 틀린 문제마다 why_wrong(왜 그 답을 골랐을지)과 key_point(다음에 기억할 한 줄).
4. confusion_notes: 학생이 '자신 없음'으로 표시한 문제와 메모, 그리고 자유 메모(free_memo)에 하나씩 답한다.
   about은 qid 또는 "memo". 헷갈린 만큼 친절하게, 세 부분으로 쓴다.
   - explain: 개념 설명 2~3문장. 학생이 왜 헷갈렸을지(두 보기가 비슷해 보인 이유 등)를 먼저 짚고 개념을 풀어 쓴다.
   - example: 구체적인 상황 예시 1~2문장. 가능하면 숫자나 생활 장면(통장, 장보기, 여행 경비, 뉴스 제목)을 쓴다.
   - summary: 다음에 같은 문제를 만나면 떠올릴 한 줄 정리.
5. summary_notes: 약점이거나 헷갈린 개념마다 꼭 기억할 핵심 2~3줄(points).
6. 사실과 다른 내용을 쓰지 않는다. 친근한 존댓말.
출력은 지정한 JSON만."""

NOTE_SCHEMA = {
    "type": "object",
    "properties": {
        "headline": {"type": "string"},
        "weaknesses": {"type": "array", "items": {"type": "object", "properties": {
            "concept_id": {"type": "string"}, "diagnosis": {"type": "string"}}, "required": ["concept_id", "diagnosis"]}},
        "wrong_notes": {"type": "array", "items": {"type": "object", "properties": {
            "qid": {"type": "string"}, "why_wrong": {"type": "string"}, "key_point": {"type": "string"}},
            "required": ["qid", "why_wrong", "key_point"]}},
        "confusion_notes": {"type": "array", "items": {"type": "object", "properties": {
            "about": {"type": "string"}, "explain": {"type": "string"}, "example": {"type": "string"},
            "summary": {"type": "string"}}, "required": ["about", "explain", "example", "summary"]}},
        "summary_notes": {"type": "array", "items": {"type": "object", "properties": {
            "concept_id": {"type": "string"}, "points": {"type": "array", "items": {"type": "string"}}},
            "required": ["concept_id", "points"]}},
    },
    "required": ["headline", "weaknesses", "wrong_notes", "confusion_notes", "summary_notes"],
}


def bank() -> list[dict]:
    return data.question_bank()["questions"]


# ---------------------------------------------------------------- 주차

def weeks(curriculum: dict | None) -> tuple[list[dict], bool]:
    """반환: (주차 목록, 기본 커리큘럼을 썼는지)"""
    if curriculum:
        plan, default = curriculum["plan"], False
    else:
        from advisor import planner
        plan, default = planner.rule_based(DEFAULT_PROFILE), True
    out = [{"week": w["week"], "title": w["title"], "concept_ids": w.get("concept_ids", [])}
           for w in plan["weeks"] if w.get("concept_ids")]
    return out, default


# ---------------------------------------------------------------- 출제

def _valid_question(q: dict, allowed: set[str]) -> bool:
    try:
        t = q.get("type", "mcq")
        n = 4 if t == "mcq" else 2
        opts = [str(o).strip() for o in q["options"]]
        return (q["concept"] in allowed and t in ("mcq", "ox") and str(q["stem"]).strip()
                and len(opts) == n and len(set(opts)) == n and (t != "ox" or opts == ["O", "X"])
                and isinstance(q["answer"], int) and 0 <= q["answer"] < n and q.get("explain"))
    except (KeyError, TypeError):
        return False


def from_bank(concept_ids: list[str], n: int = N_QUESTIONS, exclude: set[str] = frozenset()) -> list[dict]:
    """이번 주 개념에서 돌아가며 뽑는다.
    모자라면 선수 개념 문제로 채우되, 이번 주 문제 수의 절반까지만(복습이 주인공이 되지 않도록).
    선수 개념 문제에는 review=True를 붙인다."""
    cmap = data.concept_by_id()

    def round_robin(ids: list[str], k: int) -> list[dict]:
        pools = {c: [q for q in bank() if q["concept"] == c and q["id"] not in exclude] for c in ids}
        out: list[dict] = []
        while len(out) < k and any(pools.values()):
            for c in ids:
                if pools[c] and len(out) < k:
                    out.append(dict(pools[c].pop(0)))
        return out

    own = round_robin(concept_ids, n)
    if len(own) >= n:
        return own
    prereq = []
    for cid in concept_ids:
        for p in cmap[cid]["prereq"]:
            if p not in concept_ids and p not in prereq:
                prereq.append(p)
    pad = round_robin(prereq, min(n - len(own), max(2, len(own) // 2)))
    for q in pad:
        q["review"] = True
    return own + pad


def _split(total: int, k: int) -> list[int]:
    return [total // k + (1 if i < total % k else 0) for i in range(k)]


def _normalize(q: dict, cid: str) -> dict:
    """빠른 모델이 자주 틀리는 형식(개념 이름 대신 ID, OX 보기 표기)을 고쳐 준다."""
    q = dict(q)
    q["concept"] = cid                       # 개념 하나씩 따로 만들므로 그 개념으로 고정
    opts = [str(o).strip() for o in q.get("options") or []]
    if q.get("type") == "ox" or (len(opts) == 2 and opts[0][:1].upper() == "O"):
        q["type"] = "ox"
        if len(opts) == 2:
            q["options"] = ["O", "X"]
    else:
        q["type"] = "mcq"
        q["options"] = opts
    return q


def _gen_one(cid: str, n: int, ox: int, example: dict, ctx) -> tuple[list[dict], str | None]:
    """개념 하나 몫의 문제를 만든다(스레드에서 실행)."""
    import threading
    if ctx is not None:
        from streamlit.runtime.scriptrunner import add_script_run_ctx
        add_script_run_ctx(threading.current_thread(), ctx)
    maps = data.tutor_maps()["concepts"]
    c = data.concept_by_id()[cid]
    payload = {"n": n, "ox": ox,
               "concepts": [{"id": cid, "name": c["name"], "key_idea": maps[cid]["key_idea"],
                             "misconceptions": [m["belief"] for m in maps[cid]["misconceptions"]]}],
               "example": example}
    try:
        out = llm.generate_json(call_id=f"examiner.generate.{cid}.{n}", system=GEN_SYSTEM,
                                prompt=json.dumps(payload, ensure_ascii=False), schema=GEN_SCHEMA,
                                temperature=0.7, fast=True)
        qs = [_normalize(q, cid) for q in out.get("questions", [])]
        return [q for q in qs if _valid_question(q, {cid})][:n], None
    except llm.LLMError as e:
        return [], str(e)
    except Exception as e:
        return [], f"형식 오류: {e}"


def generate(concept_ids: list[str], n: int = N_QUESTIONS, n_ox: int | None = None) -> dict:
    """반환: {"questions": [...], "source": "ai"|"ai+bank"|"bank", "error": str|None}

    시연에서 오래 기다리지 않게, 개념마다 따로(동시에) 빠른 모델로 만든다.
    20문항을 한 번에 만들면 20초를 넘겨 실패하는 일이 잦았다(2026-12-12 점검)."""
    from concurrent.futures import ThreadPoolExecutor
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        ctx = get_script_run_ctx()
    except Exception:
        ctx = None
    example_q = next(q for q in bank() if q["id"] == "Q09")
    example = {k: example_q[k] for k in ("type", "stem", "options", "answer", "explain", "why_wrong")}
    n_ox = round(n * N_OX / N_QUESTIONS) if n_ox is None else n_ox
    counts, oxs = _split(n, len(concept_ids)), _split(n_ox, len(concept_ids))
    oxs = [min(o, c) for o, c in zip(oxs, counts)]
    with ThreadPoolExecutor(max_workers=len(concept_ids)) as pool:
        results = list(pool.map(lambda a: _gen_one(*a, example, ctx), zip(concept_ids, counts, oxs)))
    per = {cid: r[0] for cid, r in zip(concept_ids, results)}
    errors = [r[1] for r in results if r[1]]
    ai_qs: list[dict] = []
    while any(per.values()):                 # 개념을 돌아가며 섞는다
        for cid in concept_ids:
            if per[cid]:
                ai_qs.append(per[cid].pop(0))
    for i, q in enumerate(ai_qs):
        q["id"] = f"AI{i + 1:02d}"
        q["why_wrong"] = {str(k): v for k, v in (q.get("why_wrong") or {}).items()}
    err = None
    if len(ai_qs) < n:
        err = (errors[0] if errors and not ai_qs else
               f"AI가 만든 문제 중 {len(ai_qs)}개만 검사를 통과해서, 나머지는 문제은행으로 채웠어요.")
    questions = ai_qs + from_bank(concept_ids, n - len(ai_qs))
    questions.sort(key=lambda q: 0 if q.get("type", "mcq") == "mcq" else 1)  # 객관식 먼저, OX 나중
    source = "ai" if len(ai_qs) == n else ("ai+bank" if ai_qs else "bank")
    return {"questions": questions, "source": source, "error": err}


# ---------------------------------------------------------------- 채점 (코드)

def grade(questions: list[dict], answers: dict[str, int | None]) -> dict:
    rows = []
    for i, q in enumerate(questions, 1):
        a = answers.get(q["id"])
        rows.append({"no": i, "q": q, "chosen": a, "correct": a == q["answer"]})
    by_concept: dict[str, list[bool]] = {}
    for r in rows:
        by_concept.setdefault(r["q"]["concept"], []).append(r["correct"])
    return {"rows": rows, "score": sum(r["correct"] for r in rows), "total": len(rows),
            "accuracy": {c: sum(v) / len(v) for c, v in by_concept.items()},
            "counts": {c: (sum(v), len(v)) for c, v in by_concept.items()}}


# ---------------------------------------------------------------- 오답 및 정리 노트

def _wrong_reason(q: dict, chosen: int | None) -> str:
    if chosen is None:
        return "답을 고르지 않았어요."
    return (q.get("why_wrong") or {}).get(str(chosen)) or "정답과 다른 보기를 골랐어요."


def _summary_points(cid: str) -> list[str]:
    text = data.tutor_maps()["concepts"][cid]["summary"]
    parts = [s.strip() for s in text.replace("요. ", "요.\n").split("\n") if s.strip()]
    return parts[:3]


def rule_note(graded: dict, confusions: dict, memo: str) -> dict:
    cmap = data.concept_by_id()
    rows = graded["rows"]
    wrong = [r for r in rows if not r["correct"]]
    flagged = [r for r in rows if confusions.get(r["q"]["id"], {}).get("flag")]
    weak = sorted([c for c, a in graded["accuracy"].items() if a < 1.0],
                  key=lambda c: (graded["accuracy"][c], int(c[1:])))
    weaknesses = []
    for c in weak:
        reasons = [_wrong_reason(r["q"], r["chosen"]) for r in wrong if r["q"]["concept"] == c]
        weaknesses.append({"concept_id": c, "diagnosis": reasons[0] if reasons else "틀린 문제가 있어요."})
    wrong_notes = [{"qid": r["q"]["id"], "why_wrong": _wrong_reason(r["q"], r["chosen"]),
                    "key_point": r["q"]["explain"]} for r in wrong]
    tmaps = data.tutor_maps()["concepts"]

    def _conf(about: str, cid: str, one_line: str) -> dict:
        c = cmap[cid]
        return {"about": about, "concept_id": cid, "explain": tmaps[cid]["key_idea"],
                "example": c.get("example", ""), "summary": one_line or c["summary"]}

    conf = [_conf(r["q"]["id"], r["q"]["concept"], r["q"]["explain"]) for r in flagged]
    if memo.strip():
        scored = sorted(((sum(len(k) for k in c.get("keywords", []) if k in memo), c) for c in data.concepts()),
                        key=lambda x: -x[0])
        hit = [c for sc, c in scored if sc > 0][:1]
        if hit:
            conf.append(_conf("memo", hit[0]["id"], hit[0]["summary"]))
        else:
            conf.append({"about": "memo", "explain": "메모 내용은 아래 개념 정리 노트와 함께 다시 확인해 보세요.",
                         "example": "", "summary": ""})
    focus = weak + [r["q"]["concept"] for r in flagged if r["q"]["concept"] not in weak]
    summary = [{"concept_id": c, "points": _summary_points(c)} for c in dict.fromkeys(focus)]
    if not weak:
        headline = (f"{graded['total']}문제를 모두 맞혔어요! 헷갈렸다고 표시한 {len(flagged)}문제만 다시 확인해 보세요."
                    if flagged else f"{graded['total']}문제를 모두 맞혔어요. 다음 주차로 넘어가도 좋아요.")
    else:
        names = ", ".join(cmap[c]["name"] for c in weak[:2])
        headline = f"{graded['total']}문제 중 {graded['score']}개 정답. '{names}'에서 같은 유형의 오해가 보여요."
    return {"headline": headline, "weaknesses": weaknesses, "wrong_notes": wrong_notes,
            "confusion_notes": conf, "summary_notes": summary}


def make_note(graded: dict, confusions: dict, memo: str) -> dict:
    """반환: {"note": dict, "source": "ai"|"rule", "error": str|None}"""
    cmap = data.concept_by_id()
    rows = graded["rows"]
    payload = {
        "results": [{"qid": r["q"]["id"], "no": r["no"], "concept_id": r["q"]["concept"],
                     "concept": cmap[r["q"]["concept"]]["name"], "stem": r["q"]["stem"],
                     "chosen": None if r["chosen"] is None else r["q"]["options"][r["chosen"]],
                     "correct_answer": r["q"]["options"][r["q"]["answer"]], "is_correct": r["correct"],
                     "known_misconception_for_choice": None if r["correct"] else _wrong_reason(r["q"], r["chosen"]),
                     "flagged_confusing": bool(confusions.get(r["q"]["id"], {}).get("flag")),
                     "student_memo": confusions.get(r["q"]["id"], {}).get("note", "")}
                    for r in rows],
        "accuracy_by_concept": graded["accuracy"],
        "free_memo": memo,
        "key_ideas": {c: data.tutor_maps()["concepts"][c]["key_idea"] for c in graded["accuracy"]},
    }
    try:
        out = llm.generate_json(call_id="examiner.note", system=NOTE_SYSTEM,
                                prompt=json.dumps(payload, ensure_ascii=False), schema=NOTE_SCHEMA, temperature=0.4)
        ids = set(graded["accuracy"])
        qids = {r["q"]["id"] for r in rows}
        ok = (out.get("headline")
              and all(w.get("concept_id") in ids for w in out.get("weaknesses", []))
              and all(n.get("qid") in qids for n in out.get("wrong_notes", []))
              and all(s.get("concept_id") in ids for s in out.get("summary_notes", []))
              and all(c.get("about") in qids | {"memo"} and c.get("explain") for c in out.get("confusion_notes", [])))
        if ok:
            rule = rule_note(graded, confusions, memo)
            have = {n["qid"] for n in out["wrong_notes"]}  # 빠진 오답은 규칙 노트로 채움
            out["wrong_notes"] += [n for n in rule["wrong_notes"] if n["qid"] not in have]
            return {"note": out, "source": "ai", "error": None}
        err = "AI 노트가 검사(개념·문제 ID)에 걸려 규칙 노트를 썼어요."
    except llm.LLMError as e:
        err = str(e)
    except Exception as e:
        err = f"형식 오류: {e}"
    return {"note": rule_note(graded, confusions, memo), "source": "rule", "error": err}


def takehome_prompt(week: int, concept_names: list[str]) -> str:
    return f"""너는 내 시험관이야. 이번 주({week}주차) 공부 범위: {', '.join(concept_names)}

[1단계: 출제]
- 20문항을 내 줘. 4지선다 위주로 하고 OX를 4문항 정도 섞어 줘.
- 용어 암기보다 '왜 그런지, 그러면 어떻게 되는지'를 묻는 문제로.
- 오답 보기는 흔한 오해를 가진 사람이 고를 법하게 만들어 줘.
- 정답은 내가 다 풀 때까지 알려 주지 마.

[2단계: 채점과 노트] 내가 답과 함께 '헷갈렸던 문제 번호'와 메모를 보내면
- 채점하고, 오답마다 '내가 왜 그 답을 골랐을지'와 '기억할 한 줄'을 정리해 줘.
- 맞았어도 헷갈렸다고 한 문제와 내 메모에는 따로 설명해 줘.
- 약한 개념마다 꼭 기억할 핵심 2~3줄로 정리 노트를 만들어 줘."""
