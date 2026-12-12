"""빠른 코스(2~3분): 주제 하나를 고르면, 미리 만들어 둔 결과를 선택지로 빠르게 체험한다.
실시간 AI 호출이 없다(시연 중 사용량 한도와 무관). 내용은 data/quick_course.json.
"""
from __future__ import annotations

import json
import random
from functools import lru_cache
from pathlib import Path

from advisor import takehome as adv
from examiner import engine as ex
from librarian import engine as lb
from roommate import engine as rm
from tutor import engine as tu

PATH = Path(__file__).resolve().parent.parent / "data" / "quick_course.json"

STEPS = [  # (key, 아이콘, 이름)
    ("topic", "🎯", "주제"),
    ("advisor", "🧭", "Advisor"),
    ("librarian", "📚", "Librarian"),
    ("tutor", "💬", "Tutor"),
    ("examiner", "📝", "Examiner"),
    ("roommate", "🛋️", "Roommate"),
    ("takehome", "📦", "가져가기"),
]

# 단계마다 '실제 체험에서는 어떻게 하는지' (시연 담당자 설명용, 연한 글씨)
REAL = {
    "advisor": "실제 체험에서는 AI 지도교수가 목표·이미 아는 용어·공부 시간·방식 등을 5~6개 질문으로 묻고, "
               "공식 자료 목록 안에서 커리큘럼을 새로 짜요. 시간 예산을 넘지 않는지 코드가 검사해요.",
    "librarian": "실제 체험에서는 같은 자료로 만든 AI 팟캐스트(듣다가 청취자 질문 팝업)와 인포그래픽도 있고, "
                 "사슬마다 다음 도미노를 하나씩 맞혀 가요.",
    "tutor": "실제 체험에서는 내가 직접 쓴 질문으로 시작하고, AI 튜터가 내 답과 이유를 읽고 다음 질문을 그 자리에서 만들어요. "
             "정답을 먼저 말하지 않도록 규칙을 걸어 두었어요.",
    "examiner": "실제 체험에서는 커리큘럼 주차별로 5문항이나 20문항 시험을 보고, 헷갈렸던 점까지 적으면 AI가 "
                "약점·오답·헷갈림·개념 정리 노트를 만들어요.",
    "roommate": "실제 체험에서는 관심사를 직접 써도 되고, AI가 그 자리에서 새 비유를 만들어요. "
                "시험·문답에서 헷갈렸던 개념이 먼저 추천돼요.",
}


@lru_cache(maxsize=1)
def _data() -> dict:
    return json.loads(PATH.read_text(encoding="utf-8"))


def topics() -> list[dict]:
    return _data()["topics"]


def topic(key: str) -> dict:
    return next(t for t in topics() if t["key"] == key)


def interests() -> list[tuple[str, str]]:
    return [tuple(x) for x in _data()["interests"]]


def _shuffled(items: list, seed: str) -> list:
    out = list(items)
    random.Random(seed).shuffle(out)
    return out


# ------------------------------------------------------------------ Librarian
def chain(t: dict) -> dict:
    """도미노 그림(domino_stage)에 바로 쓰는 모양으로"""
    lib = t["librarian"]
    steps = [{"text": s["text"], "why": s["why"], "distractors": [], "concept": "", "where": ""} for s in lib["steps"]]
    return {"name": lib["chain_name"], "steps": steps}


def guess_options(t: dict) -> list[dict]:
    lib = t["librarian"]
    k = lib["guess_at"]
    opts = [{"text": lib["steps"][k]["text"], "correct": True}] + [{"text": d, "correct": False} for d in lib["distractors"]]
    return _shuffled(opts, f"{t['key']}#lib")


# ------------------------------------------------------------------ Tutor
def tutor_options(t: dict, r: int) -> list[dict]:
    return _shuffled(t["tutor"]["rounds"][r]["options"], f"{t['key']}#tut{r}")


def tutor_status(picks: list[int], options: list[dict]) -> str:
    """picks: 고른 보기 번호 순서. understood(바로) / corrected(두 번째에 고침) / confused(못 찾음)"""
    if not picks:
        return "skipped"
    if options[picks[0]]["ok"]:
        return "understood"
    if len(picks) > 1 and options[picks[1]]["ok"]:
        return "corrected"
    return "confused"


STATUS_LABEL = {
    "understood": "✅ 바로 이해", "corrected": "🔄 헷갈렸지만 스스로 고침",
    "confused": "❓ 헷갈림 발견", "skipped": "⏭️ 건너뜀",
}


# ------------------------------------------------------------------ Examiner
def grade(t: dict, answers: dict[int, int | None]) -> dict:
    rows = []
    for i, q in enumerate(t["examiner"]["questions"]):
        a = answers.get(i)
        rows.append({"no": i + 1, "q": q["q"], "chosen": a, "answer": q["answer"], "ok": a == q["answer"],
                     "options": q["options"], "why": q["why"]})
    return {"rows": rows, "score": sum(r["ok"] for r in rows), "total": len(rows)}


# ------------------------------------------------------------------ Roommate
def analogy(t: dict, interest: str) -> dict | None:
    r = t["roommate"]
    if r.get("use_prepared"):
        return rm.prepared(r["use_prepared"], interest)
    return (r.get("analogies") or {}).get(interest)


# ------------------------------------------------------------------ 가져가기
def takehome_cards(t: dict, interest: str | None) -> list[tuple[str, str, list[dict]]]:
    """[(역할, 카드 제목, items)] — 빠른 코스에서 고른 주제가 채워진 프롬프트"""
    title = t["title"]
    r1 = t["tutor"]["rounds"][0]
    w1 = t["advisor"]["weeks"][0]
    return [
        ("advisor", "🧭 Advisor · 지도교수", [
            {"label": "① 면담관 프롬프트 — 내 AI가 먼저 질문하게", "text": adv.interviewer_prompt(title)},
            {"label": "② 커리큘럼 요청 프롬프트", "text": adv.planner_template().replace("[공부할 과목]", title)},
        ]),
        ("librarian", "📚 Librarian · 자료 큐레이터",
         lb.takehome_items(topic=title, start_event=t["librarian"]["steps"][0]["text"],
                           questions=[rr["question"] for rr in t["tutor"]["rounds"]])),
        ("tutor", "💬 Tutor · 개인 튜터", [
            {"label": "소크라테스식 튜터 프롬프트", "text": tu.takehome_text(t["concept"], r1["question"])}]),
        ("examiner", "📝 Examiner · 시험관", [
            {"label": "주차 시험관 프롬프트", "text": ex.takehome_prompt(1, [w1["title"]])}]),
        ("roommate", "🛋️ Roommate · 룸메이트", [
            {"label": "룸메이트 비유 프롬프트", "text": rm.takehome_prompt(t["concept"], interest or "[내 관심사]")}]),
    ]
