"""사용자가 자기 AI(ChatGPT, Gemini, Claude 등)에 그대로 붙여 넣을 수 있는 프롬프트를 만든다.
(앱 내부 시스템 프롬프트는 JSON 출력용이라, 사람이 쓰기 좋은 형태로 다시 쓴다.)"""
from __future__ import annotations

from core import data


def interviewer_prompt(topic: str) -> str:
    return f"""너는 내 지도교수야. 나는 '{topic}'을(를) 공부하려고 해.
커리큘럼을 짜기 전에, 아래 정보를 한 번에 하나씩 질문해서 알아내 줘.
- 공부하려는 목적
- 내 현재 수준 (내가 '설명할 수 있는 용어'를 고르게 해서 판단해 줘. "얼마나 알아?" 같은 자기평가 질문은 하지 마)
- 일주일에 쓸 수 있는 시간과 전체 기간
- 선호하는 공부 방식 (듣기 / 보기 / 읽기 / 문제 풀기)
- 목적 안에서 특히 궁금한 장면
규칙:
- 질문마다 선택지를 2~4개 주고, 왜 그 질문을 하는지 한 줄로 알려 줘.
- 내 답을 보고 다음 질문을 바꿔 줘(꼬리 질문). 이미 답한 건 다시 묻지 마.
- 질문은 최대 6개. 다 모이면 "내가 파악한 너" 요약을 보여주고 맞는지 확인받아 줘."""


def planner_prompt(topic: str, profile: dict, resource_titles: list[str]) -> str:
    budget = int(round(float(profile["weekly_hours"]) * 60))
    lines = "\n".join(f"- {t}" for t in resource_titles)
    known = ", ".join(profile.get("known_terms") or []) or "없음"
    return f"""너는 내 지도교수야. 아래 정보로 '{topic}' {profile['weeks']}주 커리큘럼을 짜 줘.

[나에 대한 정보]
- 목적: {profile.get('goal')}
- 설명할 수 있는 용어: {known}
- 시간: 주 {profile['weekly_hours']:g}시간 (= 주당 {budget}분), {profile['weeks']}주
- 선호 방식: {', '.join(profile.get('style') or [])}
- 특히 궁금한 것: {profile.get('focus') or '없음'}
- 피하고 싶은 것: {', '.join(profile.get('avoid') or []) or '없음'}

[규칙]
- 자료는 아래 목록에서만 골라 줘. 목록에 없는 강의나 책을 지어내지 마.
- 주마다 자료 길이와 활동 시간을 더해서 {budget}분을 넘지 않게 해 줘. 각 주 합계도 적어 줘.
- 내가 이미 설명할 수 있는 용어는 짧게 복습만 해 줘.
- 주마다 '끝나면 스스로 확인할 수 있는 달성 기준'을 한 문장으로 넣어 줘.
- 마지막에 내 답을 어떻게 반영했는지 3줄로 알려 줘.

[자료 목록]
{lines}

[출력 형식]
표 — 주차 | 주제 | 자료(분) | 활동(분) | 합계 | 달성 기준"""


def card_items(profile: dict) -> list[dict]:
    topic = data.topic()["title"]
    titles = [f"{r['title']} ({r['org']}, {r['type']} {r['minutes']}분) {r['url']}" for r in data.resources()]
    return [
        {"label": "① 면담관 프롬프트 — 내 AI가 먼저 질문하게 만들기", "text": interviewer_prompt(topic)},
        {"label": "② 커리큘럼 요청 프롬프트 — 내 답이 채워진 버전", "text": planner_prompt(topic, profile, titles)},
    ]


def planner_template() -> str:
    """체험 전 기본판: 면담 요약과 내 자료 목록을 붙여 넣어 쓰는 커리큘럼 요청 프롬프트"""
    return """너는 내 지도교수야. 방금 면담에서 정리한 내 정보로 '[공부할 과목]' [N]주 커리큘럼을 짜 줘.

[나에 대한 정보]
(면담이 끝나고 AI가 보여 준 '내가 파악한 너' 요약을 여기에 붙여 넣기)

[규칙]
- 자료는 아래 목록에서만 골라 줘. 목록에 없는 강의나 책을 지어내지 마.
- 주마다 자료 길이와 활동 시간을 더해서 내 주당 공부 시간을 넘지 않게 해 줘. 각 주 합계도 적어 줘.
- 내가 이미 설명할 수 있는 용어는 짧게 복습만 해 줘.
- 주마다 '끝나면 스스로 확인할 수 있는 달성 기준'을 한 문장으로 넣어 줘.
- 마지막에 내 답을 어떻게 반영했는지 3줄로 알려 줘.

[자료 목록]
(내가 찾은 자료의 제목 · 길이(분) · 링크를 한 줄씩)

[출력 형식]
표 — 주차 | 주제 | 자료(분) | 활동(분) | 합계 | 달성 기준"""
