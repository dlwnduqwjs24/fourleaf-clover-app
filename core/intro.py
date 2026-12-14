"""역할 페이지 첫머리: '이 활용법이 뭐가 다른지'를 그림으로.
① 두 방식 나란히(AI 채팅 화면처럼 그린 2단) ② 프롬프트 없이 여기서 체험 → 가져가기 한 줄
③ 이렇게 활용해 보세요(내 공부에서 쓰는 상황 + 내 AI에게 하는 말).
12/14: '얻는 것'은 뺐다 — 체험은 결과물을 가져가는 곳이 아니라 써 보는 곳이라서."""
from __future__ import annotations

import re

import streamlit as st

from core import data, ui

T, I, C = ui.TOKENS, ui.icon, ui.ROLE_COLORS

CSS = f"""
<style>
.ri-cmp {{ display:grid; grid-template-columns: 1fr 1fr; gap:14px; margin: 4px 0 14px; }}
.ri-side {{ border-radius:12px; padding:20px 22px 18px; word-break: keep-all; }}
.ri-side.l {{ background:#fff; border:1px solid {T['border']}; }}
.ri-side.r {{ border:1.5px solid; }}
.ri-lab {{ display:flex; align-items:center; gap:8px; }}
.ri-lab .pill {{ font-size:.72rem; font-weight:800; border-radius:6px; padding:2px 9px; }}
.ri-side.l .pill {{ background:{T['soft']}; color:{T['muted']}; }}
.ri-side.r .pill {{ color:#fff; }}
.ri-t {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:800; font-size:1.25rem; margin:8px 0 2px; color:{T['text']}; }}
.ri-side.l .ri-t {{ color:#6B746E; }}
.ri-s {{ font-size:.84rem; color:{T['muted']}; margin-bottom:12px; }}
.ri-win {{ background:#fff; border:1px solid #DADFDC; border-radius:10px; overflow:hidden; }}
.ri-win-top {{ display:flex; align-items:center; gap:6px; height:30px; padding:0 12px; background:#F4F6F5; border-bottom:1px solid #E4E7E5;
  font-size:.7rem; color:#7A847F; font-weight:600; }}
.ri-win-top i {{ width:8px; height:8px; border-radius:50%; background:#D5DAD7; display:inline-block; }}
.ri-win-top span {{ margin-left:8px; }}
.ri-stage {{ background:#fff; padding:14px 14px 10px; min-height:160px; }}
.ri-win-in {{ display:flex; align-items:center; justify-content:space-between; margin:0 12px 12px; border:1px solid #E4E7E5;
  border-radius:8px; padding:7px 10px; font-size:.72rem; color:#A0A8A4; }}
.ri-win-in b {{ width:20px; height:20px; border-radius:5px; background:#E4E7E5; display:inline-block; }}
.ri-side.r .ri-win-in b {{ background:{T['primary']}; }}
.ri-b {{ font-size:.82rem; line-height:1.45; border-radius:4px 12px 12px 12px; padding:7px 10px; margin:0 0 6px; max-width:88%; width:fit-content; }}
.ri-b.ai {{ background:#fff; border:1px solid {T['border']}; }}
.ri-side.r .ri-b.ai {{ background:{T['soft']}; border:none; }}
.ri-b.me {{ margin-left:auto; border-radius:8px 4px 12px 12px; background:{T['primary']}; color:#fff; }}
.ri-bar {{ height:8px; border-radius:4px; background:#E4E1D7; margin:6px 0; }}
.ri-row {{ display:flex; align-items:center; gap:8px; font-size:.8rem; padding:5px 0; border-bottom:1px dashed {T['border']}; }}
.ri-row:last-child {{ border-bottom:none; }}
.ri-row b {{ font-weight:800; min-width:34px; }}
.ri-row .fl {{ margin-left:auto; display:inline-flex; align-items:center; gap:3px; font-size:.72rem; font-weight:700; }}
.ri-chips {{ display:flex; flex-wrap:wrap; gap:6px; margin-top:12px; }}
.ri-chips span {{ display:inline-flex; align-items:center; gap:4px; font-size:.76rem; font-weight:700; border-radius:6px; padding:3px 10px; }}
.ri-side.l .ri-chips span {{ background:#F6E7E4; color:#B4412F; }}
.ri-side.r .ri-chips span {{ background:{T['lime']}; color:{T['primary']}; }}
.ri-file {{ display:flex; align-items:center; gap:10px; background:#fff; border:1px solid {T['border']}; border-radius:8px;
  padding:9px 12px; margin-top:8px; font-size:.82rem; font-weight:700; }}
.ri-file small {{ display:block; font-weight:500; color:{T['muted']}; font-size:.72rem; }}
/* 한 줄 흐름 */
.ri-flow {{ display:flex; align-items:center; gap:10px; background:{T['primary']}; color:#E3EEE6; border-radius:12px;
  padding:14px 18px; margin: 0 0 14px; flex-wrap:wrap; word-break: keep-all; }}
.ri-flow .no {{ display:inline-flex; align-items:center; gap:6px; font-size:.82rem; color:#B9CFC1; text-decoration: line-through;
  text-decoration-color:#D9483B; }}
.ri-flow .st {{ display:inline-flex; align-items:center; gap:7px; font-size:.88rem; font-weight:700; color:#fff; }}
.ri-flow .st i {{ font-style:normal; width:22px; height:22px; border-radius:50%; background:{T['lime']}; color:{T['primary']};
  display:inline-flex; align-items:center; justify-content:center; font-size:.75rem; font-weight:800; }}
.ri-flow .ar {{ color:#7FA08D; }}
/* 이렇게 활용해 보세요 */
.ri-use-h {{ font-family:"Clover Display", Pretendard, sans-serif; font-size:1.15rem; font-weight:700; color:{T['text']}; margin: 6px 0 2px; }}
.ri-use-s {{ font-size:.86rem; color:{T['muted']}; margin: 0 0 12px; }}
.ri-uses {{ display:grid; grid-template-columns: repeat(3,1fr); gap:12px; margin-bottom: 18px; }}
.ri-use {{ background:#fff; border:1px solid {T['border']}; border-radius:10px; padding:16px 16px 14px; word-break: keep-all;
  display:flex; flex-direction:column; gap:10px; }}
.ri-use .w {{ font-weight:700; font-size:.95rem; color:{T['text']}; display:flex; align-items:center; gap:7px; }}
.ri-use .say {{ background:{T['soft']}; border-radius:8px; padding:10px 12px; font-size:.84rem; line-height:1.55; color:#2B3530; flex:1; }}
.ri-use .say small {{ display:block; font-size:.7rem; font-weight:700; color:{T['muted']}; margin-bottom:3px; letter-spacing:.02em; }}
@media (max-width: 900px) {{ .ri-uses {{ grid-template-columns: 1fr; }} }}
.mini-grid {{ display:grid; grid-template-columns: repeat(7,1fr); gap:4px; }}
.mini-grid span {{ height:14px; border-radius:4px; background:#E4E1D7; }}
.mini-grid em {{ font-style:normal; font-size:.62rem; color:{T['muted']}; text-align:center; }}
.mini-wave {{ display:flex; align-items:center; gap:3px; height:44px; }}
.mini-wave span {{ flex:1; border-radius:3px; }}
@media (max-width: 900px) {{ .ri-cmp, .ri-gets {{ grid-template-columns: 1fr; }} }}
</style>
"""


def _bars(n: int, widths=(92, 70, 84, 60, 76)) -> str:
    return "".join(f'<div class="ri-bar" style="width:{widths[i % len(widths)]}%"></div>' for i in range(n))


def _rows(items: list[tuple[str, str]], color: str | None = None, flag: bool = False) -> str:
    out = ""
    for a, b in items:
        fl = (f'<span class="fl" style="color:{color}">{I("flag", 12, color)} 달성 기준</span>' if flag else "")
        out += f'<div class="ri-row"><b style="color:{color or "#8C948F"}">{a}</b><span>{b}</span>{fl}</div>'
    return out


def _grid(days: list[int], color: str) -> str:
    names = "월화수목금토일"
    cells = "".join(f'<em>{d}</em>' for d in names)
    cells += "".join(f'<span style="background:{color if i in days else "#E4E1D7"}{"" if i in days else ""}"></span>'
                     for i in range(7))
    cells += "".join(f'<span style="background:{color + "66" if i in days else "#E4E1D7"}"></span>' for i in range(7))
    return f'<div class="mini-grid">{cells}</div>'



# ---------------------------------------------------------------- 주제별 예시 문구
# 역할 소개 그림 속 예시를 지금 고른 주제에 맞춘다(금리 · 미분 · 영어 회화 · 일본어 · 직접 입력).
OK, NO = ("#E6F4EC", "#16946A"), ("#FDEDEA", "#B4412F")
EX = {
    "rates": dict(
        adv_ask="금리 공부 계획 짜 줘", adv_generic=["금리의 기초", "금리와 경제", "금리와 시장", "총정리"],
        adv_profile="주식 뉴스 이해 · 기준금리 앎 · 주 3일 40분", adv_weeks=["기준금리가 뭐길래", "금리와 주가"],
        adv_get=["기준금리", "금리와 주가"], adv_mile="기준금리가 오르면 예금·대출 금리가 어떻게 되는지 한 문장으로",
        adv_n="질문 6개에 답하기",
        tut_ask="실질금리가 뭐야?", tut_q1="이자 4%, 물가 5%면 내 돈은 늘어난 걸까요?", tut_a1="늘었죠?",
        tut_q2="그 돈으로 살 수 있는 물건 수는요?", tut_found="헷갈림 발견: 명목 vs 실질",
        tut_chips=[("기준금리", True), ("실질금리", False), ("명목금리", True)], tut_review="실질금리 예시 다시 보기",
        tut_steps=["쉬운 상황", "숫자 바꾸기", "뉴스 장면"],
        ex_q3="Q3. 실질금리가 마이너스라는 뜻은?", ex_q1="Q1. 기준금리가 오르면…",
        ex_note=("실질금리", "설명 · 예: 이자 4% / 물가 5%", "정리: 이자 − 물가"),
        rm_ask="기준금리 다시 설명해 줘",
        rm_lines=["기준금리는 리그 전체의 ‘공식 규칙’ 같아. 바뀌면 모든 팀 전술이 바뀌지.",
                  "단, 규칙과 달리 금리는 시장이 미리 예상해서 움직여."],
        rm_scene="⚽ 리그 규칙이 바뀌면…", rm_map=[("규칙", "→ 기준금리"), ("전술", "→ 대출·투자")],
        rm_limit="규칙과 달리, 금리는 미리 예상돼 움직여요"),
    "derivative": dict(
        adv_ask="미분 공부 계획 짜 줘", adv_generic=["미분의 기초", "미분 공식", "미분 응용", "총정리"],
        adv_profile="전공 수학 대비 · 기울기 앎 · 주 3일 40분", adv_weeks=["평균에서 순간으로", "도함수 읽기"],
        adv_get=["순간 변화율", "도함수"], adv_mile="속도계 숫자가 ‘순간 변화율’인 이유를 한 문장으로",
        adv_n="질문 4개에 답하기",
        tut_ask="미분이 뭐야?", tut_q1="100km를 2시간에 갔으면, 출발 30분 뒤 속도계도 50이었을까요?",
        tut_a1="네, 50이요", tut_q2="중간에 신호에 멈췄다면, 그 순간 속도계는요?",
        tut_found="헷갈림 발견: 평균 vs 순간",
        tut_chips=[("기울기", True), ("순간 변화율", False), ("평균 변화율", True)],
        tut_review="순간 변화율 예시 다시 보기", tut_steps=["쉬운 상황", "숫자 바꾸기", "그래프 장면"],
        ex_q3="Q3. f′(2) = 0 이라는 뜻은?", ex_q1="Q1. 속도계에 뜬 숫자는…",
        ex_note=("순간 변화율", "설명 · 예: 속도계 60km/h", "정리: 아주 짧은 구간의 기울기"),
        rm_ask="미분 다시 설명해 줘",
        rm_lines=["미분은 레이스 게임의 ‘지금 속도계’ 같아. 랩 평균이 아니라 이 순간 숫자지.",
                  "단, 속도계는 기계가 재지만 미분은 아주 짧은 구간의 기울기로 계산해."],
        rm_scene="🏎️ 속도계에 뜬 숫자는…", rm_map=[("랩 평균 속도", "→ 평균 변화율"), ("지금 속도계", "→ 순간 변화율")],
        rm_limit="속도계와 달리, 미분은 계산으로 구해요"),
    "english": dict(
        adv_ask="영어 회화 공부 계획 짜 줘", adv_generic=["기초 표현", "일상 회화", "상황별 회화", "총정리"],
        adv_profile="교환학생 대비 · 인사는 됨 · 주 3일 40분", adv_weeks=["대답 + 되묻기", "공통점 이어 말하기"],
        adv_get=["되묻기", "이어 말하기"], adv_mile="‘How was your weekend?’에 두 문장으로 답하고 되묻기",
        adv_n="질문 4개에 답하기",
        tut_ask="스몰토크 잘하는 법 알려 줘", tut_q1="‘How was your weekend?’ 다음, 대화가 이어지려면?",
        tut_a1="Good.", tut_q2="‘Good.’ 다음에 상대가 할 말이 남았을까요?",
        tut_found="헷갈림 발견: 대답만 vs 이어 가기",
        tut_chips=[("인사", True), ("되묻기", False), ("짧은 대답", True)],
        tut_review="되묻기 표현 다시 보기", tut_steps=["쉬운 상황", "상황 바꾸기", "더 어려운 상황"],
        ex_q3="Q3. 대화가 이어지는 대답은?", ex_q1="Q1. ‘How was your weekend?’…",
        ex_note=("되묻기", "설명 · 예: Good! How about you?", "정리: 대답 + 한마디 + 되묻기"),
        rm_ask="스몰토크 다시 설명해 줘",
        rm_lines=["스몰토크는 배드민턴 랠리 같아. 받기만 하지 말고 다시 넘겨야 이어지지.",
                  "단, 랠리와 달리 대화는 이기는 게 아니라 같이 오래 치는 게 목표야."],
        rm_scene="🏸 랠리가 이어지려면…", rm_map=[("공 받아치기", "→ 질문에 대답"), ("다시 넘기기", "→ 되묻기")],
        rm_limit="랠리와 달리, 대화는 이기는 게 목표가 아니에요"),
    "japanese": dict(
        adv_ask="일본어 공부 계획 짜 줘", adv_generic=["히라가나", "기초 문법", "회화", "총정리"],
        adv_profile="여행 회화 · 히라가나 앎 · 주 3일 40분", adv_weeks=["です로 말하기", "ます로 말하기"],
        adv_get=["です", "ます"], adv_mile="처음 만난 사람에게 です·ます로 자기소개 세 문장",
        adv_n="질문 4개에 답하기",
        tut_ask="です랑 ます 차이가 뭐야?", tut_q1="‘学生だ’를 처음 만난 선배에게 말하려면?",
        tut_a1="学生ます?", tut_q2="ます는 어떤 말 뒤에 붙었죠? 学生은 명사일까요?",
        tut_found="헷갈림 발견: です vs ます",
        tut_chips=[("です", True), ("ます 붙는 자리", False), ("반말", True)],
        tut_review="ます 활용 예시 다시 보기", tut_steps=["쉬운 상황", "상황 바꾸기", "더 어려운 상황"],
        ex_q3="Q3. ‘行く’의 정중한 말은?", ex_q1="Q1. ‘学生だ’를 정중하게…",
        ex_note=("ます 붙는 자리", "설명 · 예: 行く → 行きます", "정리: 명사·형용사는 です, 동사는 ます"),
        rm_ask="です·ます 다시 설명해 줘",
        rm_lines=["です·ます는 게임의 ‘공식 대회 모드’ 같아. 친선전은 자유지만 대회에선 규칙을 지키지.",
                  "단, 대회 모드와 달리 존댓말은 상대와의 관계를 보고 골라."],
        rm_scene="🎮 대회 모드로 바꾸면…", rm_map=[("친선전", "→ 반말(だ)"), ("공식 대회", "→ です·ます")],
        rm_limit="대회와 달리, 상대와의 관계로 골라요"),
}


def _custom(title: str) -> dict:
    return dict(
        adv_ask=f"{title} 공부 계획 짜 줘", adv_generic=["기초", "핵심", "응용", "총정리"],
        adv_profile="목표 · 지금 수준 · 주 3일 40분", adv_weeks=["핵심 개념 잡기", "예시로 써 보기"],
        adv_get=["핵심 개념", "적용"], adv_mile=f"‘{title}’의 핵심을 친구에게 세 문장으로", adv_n="질문 4개에 답하기",
        tut_ask=f"{title} 설명해 줘", tut_q1="이 상황이면 어떻게 될 것 같아요?", tut_a1="음… 이렇게요?",
        tut_q2="그럼 조건을 하나 바꾸면요?", tut_found="헷갈림 발견: 비슷한 두 개념",
        tut_chips=[("기본 개념", True), ("헷갈린 부분", False), ("예시", True)],
        tut_review="헷갈린 부분 예시 다시 보기", tut_steps=["쉬운 상황", "조건 바꾸기", "더 어려운 상황"],
        ex_q3="Q3. 다음 중 맞는 설명은?", ex_q1="Q1. 이런 상황에서는…",
        ex_note=("헷갈린 개념", "설명 · 상황 예시", "정리: 한 줄 요약"),
        rm_ask=f"{title} 다시 설명해 줘",
        rm_lines=["내가 좋아하는 장면에 빗대면, 이 개념은 이런 거야.", "단, 이 비유가 안 맞는 곳도 있어."],
        rm_scene="⭐ 내 관심사 장면으로…", rm_map=[("비유 속 장면", "→ 개념"), ("비유 속 행동", "→ 결과")],
        rm_limit="비유가 안 맞는 곳까지 짚어요")


def _ex() -> dict:
    ss = st.session_state
    key = ss.get("topic_key") or "rates"
    if key == "custom":
        title = (ss.get("topic_custom") or "").strip()
        return _custom(title) if title else EX["rates"]
    return EX.get(key, EX["rates"])


def _chip(text: str, ok: bool) -> str:
    bg, fg = OK if ok else NO
    return f'<span style="background:{bg};color:{fg}">{text} · {"이해" if ok else "헷갈림"}</span>'


def _content(key: str) -> dict:
    c = C[key]
    e = _ex()
    if key == "advisor":
        return dict(
            left=("누구나 받는 계획표", f"‘{e['adv_ask']}’ 한 줄 부탁",
                  f'<div class="ri-b me">{e["adv_ask"]}</div>'
                  + _rows([(f"{i}주", w) for i, w in enumerate(e["adv_generic"], 1)]),
                  ["내 시간은 모름", "아는 것도 처음부터", "끝났는지 확인 못 함"]),
            right=("나만 받는 강의계획서", "지도교수가 먼저 묻고 설계",
                   '<div class="ri-b ai">목표가 뭐예요? 아는 용어는요? 주 며칠, 몇 시간 돼요?</div>'
                   f'<div class="ri-b me">{e["adv_profile"]}</div>'
                   + _rows([(f"{i}주", w) for i, w in enumerate(e["adv_weeks"], 1)], c, flag=True),
                   ["시간 안에 딱 맞게", "아는 건 복습으로", "주마다 달성 기준"]),
            flow=[e["adv_n"], "강의계획서·시간표 받기", "같은 프롬프트로 내 AI에서 이어 쓰기"],
            gets=[("주차별 커리큘럼", "무엇을 어떤 순서로 배울지 주마다 정리돼요.",
                   _rows([(f"{i}주", w) for i, w in enumerate(e["adv_get"], 1)], c)),
                  ("주마다 달성 기준", "‘이걸 할 수 있으면 다음 주로’ 기준이 붙어요.",
                   f'<div style="display:flex;gap:8px;align-items:center;font-size:.78rem;font-weight:700;color:{c}">'
                   f'{I("flag", 26, c)}<span>{e["adv_mile"]}</span></div>'),
                  ("요일별 공부 시간표", "주 며칠·몇 시간에 맞춰 요일마다 할 일을 나눠요.", _grid([0, 2, 4], c))])
    if key == "tutor":
        return dict(
            left=("바로 받는 정답", f"‘{e['tut_ask']}’ 하고 설명 받기",
                  f'<div class="ri-b me">{e["tut_ask"]}</div><div class="ri-b ai" style="width:92%">' + _bars(4) + '</div>',
                  ["읽고 끝", "이해했는지 모름", "다음 날 기억 안 남"]),
            right=("질문으로 찾는 빈틈", "튜터가 답 대신 질문을 3번",
                   f'<div class="ri-b ai">{e["tut_q1"]}</div>'
                   f'<div class="ri-b me">{e["tut_a1"]}</div>'
                   f'<div class="ri-b ai">{e["tut_q2"]}</div>',
                   [e["tut_found"], "맞히면 더 어려운 상황"]),
            flow=["튜터 질문에 답하기 (3번)", "헷갈린 지점 진단 받기", "같은 튜터 규칙을 내 AI에"],
            gets=[("질문 3번", "맞히면 더 어려운 상황, 틀리면 더 쉬운 예로 다시 물어요.",
                   "".join(f'<div class="ri-b ai" style="font-size:.7rem;margin-left:{i * 12}px">질문 {i + 1} · {t}</div>'
                           for i, t in enumerate(e["tut_steps"]))),
                  ("헷갈린 지점 진단", "개념마다 이해했는지, 어디서 막혔는지 표시돼요.",
                   '<div class="ri-chips" style="margin:0">' + "".join(_chip(t, ok) for t, ok in e["tut_chips"]) + '</div>'),
                  ("다음에 할 일", "헷갈린 곳만 골라 다시 볼 자료와 순서를 알려 줘요.",
                   f'<div class="ri-row">{I("square-check", 14, c)}<span>{e["tut_review"]}</span></div>'
                   f'<div class="ri-row">{I("square", 14, "#9AA39D")}<span>Examiner로 확인하기</span></div>')])
    if key == "examiner":
        return dict(
            left=("채점하고 끝나는 시험", "문제 풀고 점수 확인",
                  f'<div style="font-family:Clover Display,Pretendard;font-size:2rem;font-weight:800;color:#8C948F">7 / 10</div>'
                  + _bars(3, (80, 64, 72)),
                  ["왜 틀렸는지 모름", "헷갈렸던 건 그냥 잊음"]),
            right=("헷갈림까지 남기는 시험", "AI 채팅에서 시험 보고, 노트는 파일로",
                   f'<div class="ri-b ai">{e["ex_q3"]}</div>'
                   f'<div class="ri-b me">② … {I("flag", 12, "#fff")} 헷갈림</div>'
                   f'<div class="ri-file">{I("file-type-pdf", 24, c)}<div>오답·정리 노트.pdf<small>헷갈린 개념 설명 · 상황 예시 · 정리</small></div></div>',
                   ["흔한 오해로 만든 보기", "헷갈림 표시", "정리 노트 파일"]),
            flow=["AI 채팅에서 시험 보기", "오답·정리 노트 파일 받기", "같은 출제 규칙을 내 AI에"],
            gets=[("채팅으로 보는 시험", "AI에게 시험을 내 달라고 했을 때처럼, 대화 안에서 풀어요.",
                   f'<div class="ri-b ai" style="font-size:.7rem">{e["ex_q1"]}</div>'
                   f'<div class="ri-b me" style="font-size:.7rem">③</div>'),
                  ("헷갈림 노트", "헷갈린 개념마다 설명·상황 예시·한 줄 정리가 붙어요.",
                   f'<div style="font-size:.74rem;line-height:1.5"><b style="color:{c}">{e["ex_note"][0]}</b><br>{e["ex_note"][1]}<br>{e["ex_note"][2]}</div>'),
                  ("정리 노트 파일", "PDF로 받아 열어 보고, 내려받아 복습해요.",
                   f'<div class="ri-file" style="margin:0">{I("file-type-pdf", 26, c)}<div>정리 노트.pdf<small>1쪽 · 내려받기</small></div></div>')])
    if key == "librarian":
        wave = "".join(f'<span style="height:{h}%;background:{c}{"" if i % 3 else "88"}"></span>'
                       for i, h in enumerate([30, 60, 90, 50, 70, 100, 40, 80, 55, 35, 75, 45]))
        return dict(
            left=("검색해서 아무 자료", "블로그·영상을 하나씩 찾아 읽기",
                  _bars(5) + '<div class="ri-b ai" style="margin-top:8px">출처: 어딘가의 블로그</div>',
                  ["출처가 제각각", "어디부터 볼지 모름"]),
            right=("믿을 자료로 만든 학습물", "공식 자료만 넣고 AI가 학습물로",
                   f'<div class="mini-wave">{wave}</div>'
                   f'<div class="ri-b ai">듣다가 질문이 끼어드는 팟캐스트 · 도미노 맵 · 인포그래픽</div>',
                   ["한국은행·KDI 자료만", "듣기·따라가기·보기"]),
            flow=["공부 방식 고르기", "만들어 둔 학습물로 공부", "같은 노트북 만드는 법 가져가기"],
            gets=[("질문이 끼어드는 팟캐스트", "듣다가 멈추고 질문에 답해요.", f'<div class="mini-wave">{wave}</div>'),
                  ("도미노 맵", "뉴스 하나가 어디까지 번지는지 다음 칸을 맞혀요.",
                   f'<div style="display:flex;gap:6px;align-items:flex-end;height:60px">' + "".join(
                       f'<span style="width:30px;height:48px;border:2px solid {c};border-radius:6px;background:{"#fff" if i < 3 else c + "22"};'
                       f'transform:rotate({8 if i < 2 else 0}deg);transform-origin:100% 100%;display:inline-block"></span>' for i in range(4)) + '</div>'),
                  ("한 장 인포그래픽", "핵심 흐름을 그림 한 장으로 봐요.", _bars(3, (90, 60, 75)))])
    if key == "roommate":
        return dict(
            left=("한 번 더 듣는 교과서 설명", "같은 설명을 조금 쉽게",
                  f'<div class="ri-b me">{e["rm_ask"]}</div><div class="ri-b ai" style="width:92%">' + _bars(3) + '</div>',
                  ["비슷한 말의 반복", "금방 잊음"]),
            right=("내 관심사로 바꾼 비유", "축구·게임·요리·음악 중 고르기",
                   "".join(f'<div class="ri-b ai">{x}</div>' for x in e["rm_lines"]),
                   ["비유 → 개념 연결", "안 맞는 곳까지"]),
            flow=["관심사 고르기", "비유·연결·한계 받기", "같은 룸메이트 프롬프트를 내 AI에"],
            gets=[("관심사 비유", "내가 좋아하는 장면으로 개념을 설명해요.",
                   f'<div class="ri-b ai" style="font-size:.72rem">{e["rm_scene"]}</div>'),
                  ("비유와 개념 연결", "비유 속 무엇이 개념의 무엇인지 짝지어요.",
                   _rows(e["rm_map"], c)),
                  ("비유의 한계", "비유가 안 맞는 곳을 짚어 오해를 막아요.",
                   f'<div style="font-size:.74rem;display:flex;gap:6px;align-items:center">{I("alert-triangle", 20, c)}'
                   f'<span>{e["rm_limit"]}</span></div>')])
    return {}


def _win(body: str, title: str) -> str:
    """AI 채팅 앱 창처럼: 위 막대(점 세 개 + 제목) · 대화 · 아래 입력칸."""
    return (f'<div class="ri-win"><div class="ri-win-top"><i></i><i></i><i></i><span>{title}</span></div>'
            f'<div class="ri-stage">{body}</div><div class="ri-win-in">메시지를 입력하세요<b></b></div></div>')


def render(key: str) -> None:
    """역할 소개: 두 방식 비교 그림 · 한 줄 흐름 · 이렇게 활용해 보세요"""
    d = _content(key)
    if not d:
        return
    c = C[key]
    (lt, ls, lm, lc), (rt, rs, rm, rc) = d["left"], d["right"]
    flow = '<span class="ar">›</span>'.join(f'<span class="st"><i>{i}</i>{s}</span>' for i, s in enumerate(d["flow"], 1))
    role = next((r for r in data.roles()["roles"] if r["key"] == key), {})
    uses = "".join(f'<div class="ri-use"><div class="w">{I("clock", 16, c)}{u["when"]}</div>'
                   f'<div class="say"><small>내 AI에게 이렇게</small>“{u["say"]}”</div></div>'
                   for u in role.get("use_cases", []))
    cmp_html = ('<div class="ri-cmp">'
            f'<div class="ri-side l"><div class="ri-lab"><span class="pill">보통은</span></div><div class="ri-t">{lt}</div>'
            f'<div class="ri-s">{ls}</div>{_win(lm, "AI 채팅")}'
            f'<div class="ri-chips">{"".join(f"<span>{x}</span>" for x in lc)}</div></div>'
            f'<div class="ri-side r" style="border-color:{c}55;background:{c}0D"><div class="ri-lab">'
            f'<span class="pill" style="background:{c}">이 활용법</span></div><div class="ri-t">{rt}</div>'
            f'<div class="ri-s">{rs}</div>{_win(rm, "AI 채팅 · 네잎클로버 방식")}'
            f'<div class="ri-chips">{"".join(f"<span>{x}</span>" for x in rc)}</div></div></div>')
    html = (CSS + ui.dz(cmp_html, "비교 그림 ‘보통은 vs 이 활용법’",
                        "지금은 화면 모형으로 그린 임시 그림 · 두 칸 그림으로 다듬기 (내용은 주제에 따라 바뀜)")
            + f'<div class="ri-flow"><span class="no">{I("keyboard", 15, "#B9CFC1")} 긴 프롬프트 직접 쓰기</span>'
            f'<span class="ar">대신</span>{flow}</div>'
            + (f'<div class="ri-use-h">이렇게 활용해 보세요</div>'
               f'<div class="ri-use-s">체험으로 감을 잡았다면, 내 공부에서는 이런 때 이렇게 말해 보세요.</div>'
               f'<div class="ri-uses">{uses}</div>' if uses else ""))
    st.markdown(re.sub(r"\n\s*", " ", html), unsafe_allow_html=True)


def render_auto(key: str) -> None:
    """처음엔 크게, 한 번 써 본 뒤에는 접어서."""
    if ui.role_done(key):
        with st.expander("이 활용법이 보통 방식과 뭐가 다른지 다시 보기"):
            render(key)
    else:
        render(key)
