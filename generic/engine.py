"""금리 말고 다른 주제(미분 · 영어 회화 · 일본어 · 직접 입력)로 '체험하기'를 할 때 쓰는 엔진.

금리 주제는 공식 자료 목록·오개념 지도·문제 은행까지 갖춘 '깊은' 버전이 따로 있다.
다른 주제는 AI가 그 자리에서 만들고, AI를 못 쓰면 빠른 코스용으로 준비한 내용(data/quick_course.json)으로 대신한다.
"""
from __future__ import annotations

import json
import re

import streamlit as st

from core import llm
from quick import engine as q

RICH = "rates"   # 깊은 버전이 있는 주제


def _ai_ok() -> bool:
    return llm.is_available() or bool(st.session_state.get("demo_mode"))


def active() -> dict | None:
    """지금 고른 주제가 깊은 버전이 아니면 그 주제 정보를, 금리면 None."""
    ss = st.session_state
    key = ss.get("topic_key") or RICH
    if key == RICH:
        return None
    if key == "custom":
        name = (ss.get("topic_custom") or "").strip()
        if not name:
            return None
        return {"key": "custom", "title": name, "subject": "직접 입력", "concept": name, "one_line": "",
                "custom": True}
    try:
        return q.topic(key)
    except StopIteration:
        return None


# ------------------------------------------------------------------ Advisor: 강의계획서
ADV_SYSTEM = """너는 대학생용 AI 학습 서비스 '네잎클로버'의 지도교수(Advisor)야. 학생 정보를 보고 주차별 강의계획서를 만든다.
규칙
1. weeks 배열 길이는 정확히 n_weeks.
2. 주마다 items(자료·활동)의 minutes 합은 budget_minutes 이하.
3. items.kind는 '자료', '연습', 'Tutor', 'Examiner', 'Roommate' 중 하나. Tutor·Examiner·Roommate는 네잎클로버의 다른 역할 활동이다.
4. '자료'에는 존재를 확인할 수 없는 책·강의 제목이나 링크를 만들지 않는다. '교재의 ○○ 단원', '○○ 개념 설명 영상(공식 채널)'처럼 종류로만 쓴다.
5. title은 강의 제목처럼 20자 안의 짧은 명사구.
6. milestone은 그 주 끝에 스스로 확인할 수 있는 구체적인 행동 문장.
7. level이 '처음'이면 기초부터, goal에 맞는 연습을 넣는다. reference_weeks는 참고용 예시일 뿐 그대로 베끼지 않는다.
8. rationale은 정확히 3개. 학생의 어떤 답을 어디에 반영했는지 한 문장씩.
친근한 존댓말. 출력은 JSON만."""
ADV_SCHEMA = {
    "type": "object",
    "properties": {
        "weeks": {"type": "array", "items": {"type": "object", "properties": {
            "week": {"type": "integer"}, "title": {"type": "string"}, "milestone": {"type": "string"},
            "items": {"type": "array", "items": {"type": "object", "properties": {
                "kind": {"type": "string"}, "text": {"type": "string"}, "minutes": {"type": "integer"}},
                "required": ["kind", "text", "minutes"]}}},
            "required": ["week", "title", "items", "milestone"]}},
        "rationale": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["weeks", "rationale"],
}


def _minutes_in(text: str, default: int = 15) -> int:
    m = re.search(r"(\d+)\s*분", text or "")
    return int(m.group(1)) if m else default


def rule_plan(t: dict, profile: dict) -> dict:
    budget = int(round(float(profile["weekly_hours"]) * 60))
    base = (t.get("advisor") or {}).get("weeks") or []
    weeks = []
    for i in range(int(profile["weeks"])):
        if i < len(base):
            b = base[i]
            items = [{"kind": "자료", "text": b["material"], "minutes": _minutes_in(b["material"])},
                     {"kind": "Tutor", "text": "이번 주 개념으로 문답 3번", "minutes": 15}]
            title, ms = b["title"], b["check"]
        else:
            n = i - len(base) + 1
            items = [{"kind": "Examiner", "text": "지난 주차를 섞은 미니 시험", "minutes": 20},
                     {"kind": "Roommate", "text": "가장 헷갈린 개념을 내 관심사로 비유받기", "minutes": 10}]
            title, ms = f"실전 {n}: 배운 것 섞어 쓰기", "앞 주차 달성 기준 중 헷갈렸던 것 하나를 다시 해내기"
        used = sum(x["minutes"] for x in items)
        if budget - used >= 15:
            items.append({"kind": "연습", "text": "달성 기준을 직접 해 보고 막힌 곳 적기", "minutes": min(30, budget - used)})
        while sum(x["minutes"] for x in items) > budget and len(items) > 1:
            items.pop()
        weeks.append({"week": i + 1, "title": title, "items": items, "milestone": ms})
    rationale = [f"‘{profile['goal']}’이 목표라서, 주마다 직접 해 보는 달성 기준을 붙였어요.",
                 f"주 {float(profile['weekly_hours']):g}시간({budget}분) 안에 들어가도록 자료와 활동 시간을 더해 담았어요.",
                 f"지금 수준(‘{profile['level']}’)에서 출발해, 앞 주차가 다음 주차의 바탕이 되게 순서를 정했어요."]
    return {"weeks": weeks, "rationale": rationale}


def make_plan(t: dict, profile: dict) -> dict:
    """반환 {"plan", "source": ai|rule, "checks"}"""
    budget = int(round(float(profile["weekly_hours"]) * 60))
    n = int(profile["weeks"])
    payload = {"topic": t["title"], "subject": t["subject"], "core_concept": t["concept"], "goal": profile["goal"],
               "level": profile["level"], "budget_minutes": budget, "days_per_week": profile["schedule"].get("days"),
               "n_weeks": n, "reference_weeks": (t.get("advisor") or {}).get("weeks", [])}
    plan, source = None, "rule"
    if _ai_ok():
        try:
            out = llm.generate_json(call_id=f"generic.advisor.{t['key']}", system=ADV_SYSTEM,
                                    prompt=json.dumps(payload, ensure_ascii=False), schema=ADV_SCHEMA, temperature=0.5)
            ok = (len(out.get("weeks", [])) == n
                  and all(sum(int(i.get("minutes", 0)) for i in w["items"]) <= budget * 1.1 for w in out["weeks"]))
            if ok:
                for i, w in enumerate(out["weeks"], 1):
                    w["week"] = i
                plan, source = out, "ai"
        except llm.LLMError:
            pass
        except Exception:
            pass
    if plan is None:
        if t.get("custom"):
            return {"plan": None, "source": "none", "checks": []}
        plan = rule_plan(t, profile)
    over = [w["week"] for w in plan["weeks"] if sum(int(i["minutes"]) for i in w["items"]) > budget]
    checks = [{"label": f"주마다 {budget}분 안에 들어감", "ok": not over,
               "detail": "넘는 주차 " + ", ".join(map(str, over)) if over else "모든 주차"},
              {"label": f"기간 {n}주와 주차 수 일치", "ok": len(plan["weeks"]) == n, "detail": f"{len(plan['weeks'])}주"},
              {"label": "있지도 않은 강의·링크를 만들지 않음", "ok": True, "detail": "자료는 종류로만 적기"}]
    return {"plan": plan, "source": source, "checks": checks}


# ------------------------------------------------------------------ Examiner: 문제와 노트
EX_SYSTEM = """너는 대학생용 AI 학습 서비스 '네잎클로버'의 시험관(Examiner)이야. 주제 하나로 객관식 문제를 낸다.
규칙
1. 문제 수는 정확히 n. 보기는 3개, answer는 0부터 센 정답 번호.
2. 오답 보기는 그 주제를 처음 배우는 학생이 실제로 할 법한 '흔한 오해'로 만든다.
   단, 오답은 어떤 기준으로 봐도 틀려야 한다. 일상·구어에서 맞게 쓰이는 표현을 오답으로 넣지 않는다(정답이 둘이 되지 않게).
3. why: 정답 해설 1~2문장. 흔한 오해가 왜 틀렸는지도 짚는다. 사실과 다른 내용, 틀린 계산을 쓰지 않는다.
친근한 존댓말. 출력은 JSON만."""
EX_SCHEMA = {"type": "object", "properties": {"questions": {"type": "array", "items": {"type": "object", "properties": {
    "q": {"type": "string"}, "options": {"type": "array", "items": {"type": "string"}}, "answer": {"type": "integer"},
    "why": {"type": "string"}}, "required": ["q", "options", "answer", "why"]}}}, "required": ["questions"]}


def exam_questions(t: dict, n: int = 6) -> tuple[list[dict], str]:
    if _ai_ok():
        try:
            out = llm.generate_json(call_id=f"generic.exam.{t['key']}", system=EX_SYSTEM, schema=EX_SCHEMA,
                                    prompt=json.dumps({"topic": t["title"], "core_concept": t["concept"], "n": n,
                                                       "examples": (t.get("examiner") or {}).get("questions", [])},
                                                      ensure_ascii=False), temperature=0.5, fast=True)
            qs = [x for x in out.get("questions", []) if len(x.get("options", [])) >= 2
                  and isinstance(x.get("answer"), int) and 0 <= x["answer"] < len(x["options"]) and x.get("why")]
            if len(qs) >= 3:
                return qs[:n], "ai"
        except Exception:
            pass
    return list((t.get("examiner") or {}).get("questions", [])), "prepared"


def exam_note(t: dict, qs: list[dict], answers: dict[int, int], flags: dict[int, dict], memo: str) -> dict:
    """노트(코드로 만듦): 오답 · 헷갈림(설명·예시·정리) · 핵심 정리"""
    summary = list((t.get("examiner") or {}).get("summary", []))
    example = t.get("example", "")
    wrong, conf = [], []
    for i, x in enumerate(qs):
        a = answers.get(i)
        if a != x["answer"]:
            wrong.append({"no": i + 1, "q": x["q"], "mine": x["options"][a] if a is not None else "(안 고름)",
                          "right": x["options"][x["answer"]], "why": x["why"]})
        f = flags.get(i) or {}
        if f.get("flag"):
            conf.append({"no": i + 1, "q": x["q"], "ok": a == x["answer"], "note": f.get("note", ""),
                         "explain": x["why"], "example": example,
                         "summary": summary[min(i, len(summary) - 1)] if summary else ""})
    if memo.strip():
        conf.append({"no": None, "q": "내 메모: " + memo.strip(), "ok": None, "note": "",
                     "explain": " ".join(summary[:2]), "example": example, "summary": summary[-1] if summary else ""})
    score = sum(answers.get(i) == x["answer"] for i, x in enumerate(qs))
    head = (f"{len(qs)}문제를 모두 맞혔어요! 헷갈렸다고 표시한 것만 다시 보면 돼요." if not wrong
            else f"{len(qs)}문제 중 {score}개 정답. 틀린 {len(wrong)}문제에 공통된 오해가 있는지 노트로 확인해요.")
    return {"score": score, "total": len(qs), "headline": head, "wrong": wrong, "confusions": conf, "summary": summary}


def note_pdf(t: dict, note: dict) -> bytes:
    from datetime import date

    from examiner import pdf as P

    pdf = P.new_pdf()
    pdf.add_page()
    pdf.set_font("N", "B", 20)
    pdf.set_text_color(*P.GREEN)
    pdf.cell(0, 11, f"{t['title']} 오답·정리 노트")
    pdf.ln(12)
    P._p(pdf, f"{date.today():%Y. %m. %d.} · 점수 {note['score']} / {note['total']}", 9, color=P.GRAY)
    P._p(pdf, note["headline"], 11, bold=True)
    if note["wrong"]:
        P._h(pdf, "① 오답 노트", P.RED)
        for w in note["wrong"]:
            P._p(pdf, f"Q{w['no']}. {w['q']}", 10.5, bold=True)
            P._p(pdf, f"내 답: {w['mine']}   →   정답: {w['right']}", 9.5, color=P.GRAY, indent=4)
            P._p(pdf, w["why"], 10, indent=4)
    if note["confusions"]:
        P._h(pdf, "② 긴가민가했던 문제")
        for c in note["confusions"]:
            P._p(pdf, (f"Q{c['no']}. " if c["no"] else "") + c["q"], 10.5, bold=True)
            if c.get("note"):
                P._p(pdf, f"내가 적은 것: {c['note']}", 9.5, color=P.GRAY, indent=4)
            P._box(pdf, "개념 설명", c["explain"])
            P._box(pdf, "이런 상황이에요", c["example"])
            P._box(pdf, "한 줄 정리", c["summary"])
    if note["summary"]:
        P._h(pdf, "③ 핵심 정리")
        for s in note["summary"]:
            P._p(pdf, f"• {s}", 10, indent=4)
    return bytes(pdf.output())


# ------------------------------------------------------------------ Roommate
def analogy(t: dict, interest: str, question: str = "") -> dict:
    from roommate import engine as rm

    payload = {"concept": t["concept"], "key_idea": " ".join((t.get("examiner") or {}).get("summary", [])) or t["title"],
               "interest": interest, "student_question": question or None}
    if _ai_ok():
        try:
            out = llm.generate_json(call_id=f"generic.roommate.{t['key']}.{interest}",
                                    system=rm.SYSTEM.replace("경제 개념", "개념"),
                                    prompt=json.dumps(payload, ensure_ascii=False), schema=rm.SCHEMA, temperature=0.8)
            if rm._valid(out):
                out["mapping"], out["limits"] = out["mapping"][:4], out["limits"][:2]
                return {"result": out, "source": "ai"}
        except Exception:
            pass
    prepared = q.analogy(t, interest) if not t.get("custom") else None
    return {"result": prepared, "source": "prepared" if prepared else "none"}
