"""Advisor ② 설계자: 채워진 프로필 + 개념 목록 + 자료 목록 → 주차별 커리큘럼.

'그냥 AI'와의 차이를 코드로 보장하는 검사 3가지
1) 자료 실존: 추천한 자료 ID가 우리 목록에 있어야 한다 (없는 강의를 지어낼 수 없음)
2) 시간 예산: 주마다 (자료 길이 + 활동 시간) ≤ 주당 시간
3) 형식: 주차 수가 사용자가 말한 기간과 같아야 한다
검사에 걸리면 이유를 붙여 1회 재생성 → 그래도 실패하면 코드가 규칙으로 직접 만든다.
"""
from __future__ import annotations

import json
import math

from core import data, llm

ROLE_KEYS = ["librarian", "tutor", "examiner", "roommate"]

SYSTEM = """너는 대학생용 AI 학습 서비스 '네잎클로버'의 지도교수(Advisor) 중 '커리큘럼 설계자'야.
학생 프로필, 개념 목록, 자료 목록을 받아 주차별 커리큘럼을 만든다.

반드시 지킬 규칙
1. 주차 수는 profile.weeks와 정확히 같다.
2. resource_ids에는 제공된 자료 목록의 id만 쓴다. 목록에 없는 강의·영상·책을 절대 만들지 않는다.
3. 각 주의 (자료 minutes 합 + 활동 minutes 합)은 budget_minutes_per_week 이하. 그러면서 예산의 70% 이상은 채운다.
4. 학생이 이미 설명할 수 있는 용어(known_terms)와 관련된 개념은 짧게 복습만 하고, 모르는 개념에 시간을 쓴다.
5. 선호 방식(style)을 반영한다: 듣기→type '듣기' 자료, 보기→'영상'·'보기' 자료, 읽기→'읽기' 자료, 풀기→examiner 활동.
6. avoid를 반영한다. 예: '긴 글'을 피하면 15분 넘는 읽기 자료를 넣지 않는다.
7. focus(관심 포인트)와 관련된 개념을 가능한 한 앞 주차에 두되, 선수 개념(prereq)이 먼저 오게 한다.
8. 각 주에 네잎클로버 역할 활동을 1~2개 넣는다. role은 librarian, tutor, examiner, roommate 중 하나.
   활동 문장은 '무엇을 하는지'가 구체적인 '~하기' 문장이어야 한다. 예: "Tutor와 '금리가 오르면 주가는?' 문답 3번 하기"
   이미 resource_ids에 넣은 자료를 활동으로 한 번 더 적지 않는다.
9. milestone은 그 주 끝에 스스로 확인할 수 있는 행동 문장. 예: "기준금리 인상이 대출이자를 거쳐 소비를 줄이는 과정을 3문장으로 설명할 수 있다"
10. 결과는 강의계획서 모양으로 보여 준다. 그래서 주차 title은 강의 제목처럼 20자 안의 짧은 명사구로 쓴다.
    예: "기준금리가 뭐길래", "금리와 주가의 시소". 개념 이름을 쉼표로 늘어놓지 않는다.
11. rationale은 정확히 3개. 각각 학생의 어떤 답을 커리큘럼의 어디에 어떻게 반영했는지 한 문장으로.
말투는 친근한 존댓말. 출력은 지정한 JSON만."""

SCHEMA = {
    "type": "object",
    "properties": {
        "weeks": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "week": {"type": "integer"},
                    "title": {"type": "string"},
                    "concept_ids": {"type": "array", "items": {"type": "string"}},
                    "resource_ids": {"type": "array", "items": {"type": "string"}},
                    "activities": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "role": {"type": "string"},
                                "text": {"type": "string"},
                                "minutes": {"type": "integer"},
                            },
                            "required": ["role", "text", "minutes"],
                        },
                    },
                    "milestone": {"type": "string"},
                },
                "required": ["week", "title", "concept_ids", "resource_ids", "activities", "milestone"],
            },
        },
        "rationale": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["weeks", "rationale"],
}


def budget_minutes(profile: dict) -> int:
    return int(round(float(profile["weekly_hours"]) * 60))


def week_minutes(week: dict) -> int:
    res = data.all_resources_by_id()
    m = sum(res[r]["minutes"] for r in week.get("resource_ids", []) if r in res)
    m += sum(int(a.get("minutes", 0)) for a in week.get("activities", []))
    return m


SOFT = "[권장] "   # 이 표시가 붙은 오류만 남으면, 다시 만든 AI 결과를 그대로 쓴다


def validate(plan: dict, profile: dict) -> list[str]:
    errors = []
    res = data.all_resources_by_id()
    concepts = data.concept_by_id()
    weeks = plan.get("weeks") or []
    if len(weeks) != int(profile["weeks"]):
        errors.append(f"주차 수가 {len(weeks)}개예요. 정확히 {profile['weeks']}개여야 해요.")
    budget = budget_minutes(profile)
    for w in weeks:
        n = w.get("week")
        bad = [r for r in w.get("resource_ids", []) if r not in res]
        if bad:
            errors.append(f"{n}주차: 목록에 없는 자료 ID {bad}를 썼어요.")
        badc = [c for c in w.get("concept_ids", []) if c not in concepts]
        if badc:
            errors.append(f"{n}주차: 목록에 없는 개념 ID {badc}를 썼어요.")
        badr = [a.get("role") for a in w.get("activities", []) if a.get("role") not in ROLE_KEYS]
        if badr:
            errors.append(f"{n}주차: 알 수 없는 역할 {badr}.")
        total = week_minutes(w)
        if total > budget:
            errors.append(f"{n}주차: 총 {total}분으로 주당 예산 {budget}분을 넘어요.")
        elif total < budget * 0.5:
            errors.append(SOFT + f"{n}주차: 총 {total}분으로 주당 예산 {budget}분의 절반도 안 돼요. "
                                 "자료나 활동을 더 넣어 예산의 70% 이상을 채워 주세요.")
    if len(plan.get("rationale") or []) < 1:
        errors.append("rationale이 비어 있어요.")
    return errors


def _prompt(profile: dict, errors: list[str] | None = None) -> str:
    payload = {
        "profile": profile,
        "budget_minutes_per_week": budget_minutes(profile),
        "concepts": [{k: c[k] for k in ("id", "name", "term", "prereq")} for c in data.concepts()],
        "resources": [
            {"id": r["id"], "title": r["title"], "type": r["type"], "minutes": r["minutes"],
             "level": r.get("level", ""), "concepts": r["concepts"]}
            for r in data.resources() + data.internal_resources()
        ],
        "roles": {"librarian": "AI 팟캐스트·도미노 맵으로 자료 학습", "tutor": "질문형 문답으로 이해 점검",
                  "examiner": "시험 후 오답 분석", "roommate": "관심사 비유로 설명"},
    }
    text = json.dumps(payload, ensure_ascii=False)
    if errors:
        text += "\n\n직전 결과가 아래 검사에 걸렸어요. 고쳐서 다시 만들어 주세요:\n- " + "\n- ".join(errors)
    return text


def generate(profile: dict) -> dict:
    """반환: {"plan": dict, "source": "ai"|"ai_retry"|"rule", "checks": [...], "ai_error": str|None}"""
    errors: list[str] = []
    ai_error = None
    for attempt in range(2):
        try:
            plan = llm.generate_json(
                call_id=f"advisor.plan.{attempt}",
                system=SYSTEM,
                prompt=_prompt(profile, errors if attempt else None),
                schema=SCHEMA,
                temperature=0.4,
                fast=attempt == 0,   # 먼저 빠른 모델로, 검사에 걸리면 더 좋은 모델로 다시
            )
            errors = validate(plan, profile)
            if not errors or (attempt == 1 and all(e.startswith(SOFT) for e in errors)):
                return {"plan": plan, "source": "ai" if attempt == 0 else "ai_retry",
                        "checks": checks_summary(plan, profile), "ai_error": None}
        except llm.LLMError as e:
            ai_error = str(e)
            break
        except Exception as e:
            ai_error = f"형식 오류: {e}"
            errors = [f"JSON 형식 오류: {e}"]
    plan = rule_based(profile)
    return {"plan": plan, "source": "rule", "checks": checks_summary(plan, profile),
            "ai_error": ai_error or ("검사 실패: " + "; ".join(errors) if errors else None)}


def checks_summary(plan: dict, profile: dict) -> list[dict]:
    budget = budget_minutes(profile)
    res = data.all_resources_by_id()
    all_ids = [r for w in plan["weeks"] for r in w.get("resource_ids", [])]
    over = [w["week"] for w in plan["weeks"] if week_minutes(w) > budget]
    ext = {r for r in all_ids if r in res and "url" in res[r]}
    own = {r for r in all_ids if r in res and "url" not in res[r]}
    return [
        {"label": "추천 자료가 모두 실제 목록에 있음", "ok": all(r in res for r in all_ids),
         "detail": f"공식 자료 {len(ext)}개 + 네잎클로버 학습물 {len(own)}개"},
        {"label": f"주마다 {budget}분(주 {profile['weekly_hours']:g}시간) 안에 들어감", "ok": not over,
         "detail": "최대 " + str(max(week_minutes(w) for w in plan["weeks"])) + "분"},
        {"label": f"기간 {profile['weeks']}주와 주차 수 일치", "ok": len(plan["weeks"]) == int(profile["weeks"]),
         "detail": f"{len(plan['weeks'])}주"},
    ]


# ---------- 규칙 기반 대체 커리큘럼 (AI 실패 시) ----------

def _known_concepts(profile: dict) -> set[str]:
    known = " ".join(profile.get("known_terms") or [])
    return {c["id"] for c in data.concepts() if c["term"].split("(")[0] in known or c["name"] in known}


def _style_pref(r: dict, style: list[str]) -> int:
    s = " ".join(style)
    score = 0
    if "듣기" in s and r["type"] == "듣기":
        score += 3
    if "보기" in s and r["type"] in ("영상", "보기"):
        score += 2
    if "읽기" in s and r["type"] == "읽기":
        score += 2
    return score


def concept_order(profile: dict) -> list[dict]:
    """선수 개념을 지키면서, 관심 포인트(focus)와 관련된 개념(과 그 선수 개념)을 앞으로 당긴다."""
    cmap = data.concept_by_id()
    focus = profile.get("focus", "") or ""
    hits = [c["id"] for c in data.concepts() if any(k in focus for k in c.get("keywords", []))]
    first: list[str] = []

    def add_with_prereq(cid: str) -> None:
        for p in cmap[cid]["prereq"]:
            add_with_prereq(p)
        if cid not in first:
            first.append(cid)

    for cid in sorted(hits, key=lambda x: int(x[1:])):
        add_with_prereq(cid)
    rest: list[str] = []
    for c in data.concepts():  # 원래 순서도 선수 개념 순서를 따른다
        add = [c["id"]]
        while add:
            cid = add.pop()
            if cid in first or cid in rest:
                continue
            missing = [p for p in cmap[cid]["prereq"] if p not in first and p not in rest]
            if missing:
                add.extend([cid] + missing)
            else:
                rest.append(cid)
    return [cmap[cid] for cid in first + rest]


def rule_based(profile: dict) -> dict:
    weeks_n = int(profile["weeks"])
    budget = budget_minutes(profile)
    known = _known_concepts(profile)
    order = concept_order(profile)
    per = math.ceil(len(order) / weeks_n)
    avoid_long = "긴 글" in " ".join(profile.get("avoid") or [])
    style = profile.get("style") or []
    pool = data.resources() + data.internal_resources()
    used: set[str] = set()
    role_cycle = [("tutor", "이번 주 핵심 개념으로 문답 3번", 15),
                  ("examiner", "미니 시험(5문항) 보고 오답 분석 확인", 15),
                  ("roommate", "가장 헷갈린 개념을 내 관심사로 비유해 달라고 하기", 10)]
    weeks = []
    covered: set[str] = set()
    for i in range(weeks_n):
        chunk = order[i * per:(i + 1) * per]
        cids = [c["id"] for c in chunk]
        covered |= set(cids)
        new_ids = set(cids) - known  # 이미 아는 개념은 자료 없이 복습만
        act = role_cycle[i % len(role_cycle)]
        if "풀기" in " ".join(style) and act[0] != "examiner":
            act = role_cycle[1]
        activities = [{"role": act[0], "text": act[1], "minutes": act[2]}]
        remain = budget - act[2]
        # 이번 주 새 개념을 다루고, 아직 안 배운 개념이 섞이지 않은 자료만
        cands = [r for r in pool if r["id"] not in used and set(r["concepts"]) & new_ids
                 and len(set(r["concepts"]) - covered - known) <= 1]  # 아직 안 배운 개념은 최대 1개까지만
        if avoid_long:
            cands = [r for r in cands if not (r["type"] == "읽기" and r["minutes"] > 15)]
        cands.sort(key=lambda r: (-len(set(r["concepts"]) & new_ids), -_style_pref(r, style), r["minutes"]))
        rids = []
        for r in cands:
            if len(rids) >= 4:
                break
            if r["minutes"] <= remain:
                rids.append(r["id"])
                used.add(r["id"])
                remain -= r["minutes"]
        if remain >= 30 and act[0] != "examiner":  # 시간이 남으면 시험으로 확인
            activities.append({"role": "examiner", "text": "미니 시험(5문항)으로 이번 주 개념 확인", "minutes": 15})
        new_names = [c["name"] for c in chunk if c["id"] not in known] or [c["name"] for c in chunk] or ["복습"]
        title = new_names[0] if len(new_names) == 1 else f"{new_names[0]}에서 {new_names[-1]}까지"
        if any(c["id"] in known for c in chunk):
            title += " (아는 개념은 복습)"
        weeks.append({
            "week": i + 1,
            "title": title,
            "concept_ids": cids,
            "resource_ids": rids,
            "activities": activities,
            "milestone": f"‘{chunk[-1]['name'] if chunk else '이번 주 개념'}’을 뉴스 한 장면에 빗대 친구에게 3문장으로 설명하기",
        })
    rationale = [
        f"주 {profile['weekly_hours']:g}시간({budget}분)에 맞춰 자료 길이를 더해 넘치지 않게 담았어요.",
        (f"이미 설명할 수 있는 '{', '.join(profile['known_terms'])}'은(는) 복습으로만 두고, 자료 시간은 모르는 개념에 썼어요."
         if profile.get("known_terms") else "아는 용어가 없다고 해서, 기초 개념부터 선수 개념 순서대로 쌓았어요."),
        f"선호 방식({', '.join(s.split(' (')[0] for s in (profile.get('style') or []))})에 맞는 자료를 먼저 골랐어요"
        + (f", 관심 포인트('{profile['focus']}')와 관련된 개념을 앞 주차로 당겼어요." if profile.get("focus") else "."),
    ]
    return {"weeks": weeks, "rationale": rationale}
