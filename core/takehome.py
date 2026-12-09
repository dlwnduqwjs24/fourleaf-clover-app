"""가져가기: 역할마다 '내 환경에서 똑같이 쓰는 법'을 모은다.
체험한 역할은 체험 때 저장된 카드(내 답이 채워진 버전), 아직 안 한 역할은 [ ]만 바꿔 쓰는 기본판."""
from __future__ import annotations

from advisor import takehome as adv
from examiner import engine as ex
from librarian import engine as lb
from roommate import engine as rm
from tutor import engine as tu

ROLE_ORDER = ["advisor", "librarian", "tutor", "examiner", "roommate"]

WHERE = {
    "advisor": "평소 쓰는 AI 채팅(ChatGPT·Gemini·Claude 등). ①로 면담을 받고, 면담 요약이 나오면 ②로 커리큘럼을 요청해요.",
    "librarian": "Gemini Notebook(구 NotebookLM). 주제 하나에 노트북 하나를 만들고 그 안에서 차례대로 해요.",
    "tutor": "평소 쓰는 AI 채팅. 막히는 질문이 생길 때마다 새 대화에 붙여 넣어요.",
    "examiner": "평소 쓰는 AI 채팅. 한 주 공부가 끝나면 그 주 범위로 시험을 봐요.",
    "roommate": "평소 쓰는 AI 채팅. 시험·문답에서 끝까지 헷갈린 개념에 써요.",
}

FLOW = {
    "advisor": "지도교수에게 면담받고 주차별 커리큘럼을 받는다",
    "librarian": "커리큘럼 자료를 Gemini Notebook에 넣어 팟캐스트·도미노 맵·인포그래픽으로 바꾼다",
    "tutor": "공부하다 막히는 질문은 튜터에게 — 답 대신 질문으로 스스로 찾는다",
    "examiner": "주말엔 그 주 범위로 시험을 보고 오답·정리 노트를 만든다",
    "roommate": "노트에 남은 헷갈린 개념은 룸메이트에게 내 관심사로 비유해 달라고 한다",
}

TIP = ("매번 붙여 넣기 번거롭다면: Gemini의 Gem, ChatGPT의 프로젝트, Claude의 프로젝트처럼 "
       "'지침'을 저장해 두는 기능에 넣어 두면 다음부터는 질문만 하면 돼요.")


def generic_items(role: str) -> list[dict]:
    if role == "advisor":
        return [
            {"label": "① 면담관 프롬프트 — 내 AI가 먼저 질문하게 만들기",
             "text": adv.interviewer_prompt("[공부할 과목]")},
            {"label": "② 커리큘럼 요청 프롬프트 — 면담 요약과 내 자료 목록을 붙여 넣기",
             "text": adv.planner_template()},
        ]
    if role == "librarian":
        return lb.takehome_items()
    if role == "tutor":
        return [{"label": "소크라테스식 튜터 프롬프트",
                 "text": tu.takehome_text("[공부하는 개념]", "[내가 궁금한 질문]")}]
    if role == "examiner":
        return [{"label": "주차 시험관 프롬프트",
                 "text": ex.takehome_prompt("[N]", ["[이번 주 공부 범위]"])}]
    if role == "roommate":
        return [{"label": "룸메이트 비유 프롬프트",
                 "text": rm.takehome_prompt("[헷갈리는 개념]", "[내 관심사: 축구, 게임, 요리 …]")}]
    return []


def sections(roles: list[str], cards: list[dict], role_info: dict[str, dict]) -> list[dict]:
    """고른 역할 순서대로 [{role, title, personal, where, items}]"""
    by_role = {c["role"]: c for c in cards}
    out = []
    for r in ROLE_ORDER:
        if r not in roles:
            continue
        info = role_info[r]
        card = by_role.get(r)
        out.append({
            "role": r,
            "title": f"{info['icon']} {info['name']} · {info['ko']}",
            "personal": bool(card),
            "where": WHERE[r],
            "items": card["items"] if card else generic_items(r),
        })
    return out


def to_markdown(secs: list[dict]) -> str:
    lines = ["# 네잎클로버 · 내 환경으로 가져가기", ""]
    if len(secs) > 1:
        lines += ["## 이어 쓰는 순서", ""]
        lines += [f"{i}. {FLOW[s['role']]}" for i, s in enumerate(secs, 1)] + [""]
    lines += [f"> {TIP}", ""]
    for s in secs:
        lines += [f"## {s['title']}" + (" (내 체험이 반영된 버전)" if s["personal"] else " (기본판: [ ]만 바꿔 쓰기)"),
                  "", f"어디에: {s['where']}", ""]
        for it in s["items"]:
            lines += [f"### {it['label']}"]
            if it.get("where"):
                lines += [f"어디에: {it['where']}"]
            lines += ["", "```", it["text"], "```", ""]
    return "\n".join(lines)
