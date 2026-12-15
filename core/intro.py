"""역할 소개 페이지(12/14부터 체험 화면과 나뉨): '이 활용법이 뭐가 다른지'를 실제 대화처럼.
① 머리말(이 활용법의 이름 · 한 줄) ② 보통은 vs 이 활용법 — 실제 AI 채팅처럼 그린 두 대화
   (보통은: 받고 끝 → 다음 날 다시 막힘 / 이 활용법: 대화가 깊어지며 스스로 이해에 닿음) ③ 체험 흐름 세 단계.
'얻는 것'·'이렇게 활용해 보세요'는 뺐다(주엽) — 체험은 써 보는 곳이라서."""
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
/* 12/14 대화 비교 다듬기 */
.ri-head {{ margin: 4px 0 18px; word-break: keep-all; }}
.ri-head .k {{ font-size:.82rem; font-weight:800; letter-spacing:.02em; }}
.ri-head .h {{ font-family:"Clover Display", Pretendard, sans-serif; font-size:1.6rem; font-weight:800; color:{T['text']}; margin:4px 0 6px; }}
.ri-head p {{ color:{T['muted']}; font-size:.95rem; margin:0; max-width:760px; line-height:1.6; }}
.ri-side {{ display:flex; flex-direction:column; }}
.ri-side .ri-win {{ flex:1; display:flex; flex-direction:column; }}
.ri-side .ri-stage {{ flex:1; }}
.ri-b.long {{ color:#4B5550; font-size:.78rem; line-height:1.55; max-width:92%; position:relative; max-height:74px; overflow:hidden; }}
.ri-b.long::after {{ content:""; position:absolute; left:0; right:0; bottom:0; height:26px; background:linear-gradient(transparent, #fff); }}
.ri-side.r .ri-b.long::after {{ background:linear-gradient(transparent, {T['soft']}); }}
.ri-sep {{ display:flex; align-items:center; gap:8px; margin:12px 0 8px; font-size:.68rem; color:#9AA39D; font-weight:700; }}
.ri-sep::before, .ri-sep::after {{ content:""; flex:1; height:1px; background:#E8EBE9; }}
.ri-lv {{ display:block; width:fit-content; font-size:.64rem; font-weight:800; border-radius:4px; padding:1px 6px; margin-bottom:4px; }}
.ri-lv.l1 {{ background:#E7F4EE; color:#2F8A64; }} .ri-lv.l2 {{ background:#CFEBDD; color:#1F7A55; }}
.ri-lv.l3 {{ background:#16946A; color:#fff; }}
.ri-b.ai.ok {{ display:flex; gap:6px; align-items:flex-start; background:#fff !important; border-width:1.5px !important; border-style:solid !important; font-weight:700; }}
.ri-b.ai.ok svg {{ flex:0 0 auto; margin-top:1px; }}
.ri-b.doc {{ width:92%; max-width:92%; background:#fff !important; border:1px solid {T['border']} !important; padding:6px 10px; }}
.ri-mile {{ display:flex; gap:5px; align-items:flex-start; font-size:.72rem; font-weight:700; padding-top:6px; }}
.ri-opts {{ display:flex; flex-direction:column; gap:4px; margin:-2px 0 8px 0; width:80%; }}
.ri-opt {{ font-size:.76rem; border:1px solid {T['border']}; border-radius:6px; padding:4px 9px; background:#fff; }}
.ri-opt.on {{ border-color:{T['primary']}; color:{T['primary']}; font-weight:700; }}
.ri-flag {{ background:#FDEDEA; color:#B4412F; border-radius:4px; padding:1px 6px; font-size:.68rem; font-weight:800; }}
.ri-sr {{ font-size:.76rem; padding:5px 0; border-bottom:1px dashed {T['border']}; color:#1F5FBF; }}
.ri-sr:last-child {{ border-bottom:none; }}
.ri-sr small {{ display:block; color:#8A938E; font-size:.64rem; }}
.ri-srcs {{ display:flex; flex-wrap:wrap; gap:5px; margin-bottom:8px; }}
.ri-srcs span {{ display:inline-flex; align-items:center; gap:4px; font-size:.7rem; font-weight:700; border:1px solid {T['border']};
  border-radius:6px; padding:3px 8px; background:#fff; }}
.ri-mats {{ display:grid; grid-template-columns:repeat(3,1fr); gap:6px; margin:0 0 8px; width:92%; }}
.ri-mat {{ background:#fff; border:1px solid {T['border']}; border-radius:8px; padding:7px 8px; font-size:.74rem; }}
.ri-mat b {{ display:block; margin-top:2px; }} .ri-mat small {{ color:#8A938E; font-size:.64rem; }}
.ri-flow2 {{ border:1px solid {T['border']}; border-radius:12px; padding:14px 18px 16px; margin:0 0 6px; background:#fff; }}
.ri-flow-h {{ display:flex; align-items:center; gap:7px; font-size:.82rem; font-weight:700; color:{T['muted']}; margin-bottom:10px; }}
.ri-steps {{ display:flex; align-items:center; gap:10px; flex-wrap:wrap; }}
.ri-step {{ display:flex; align-items:center; gap:9px; flex:1; min-width:200px; background:{T['soft']}; border-radius:8px;
  padding:10px 12px; font-size:.9rem; font-weight:700; color:{T['text']}; word-break: keep-all; }}
.ri-step i {{ font-style:normal; flex:0 0 auto; width:24px; height:24px; border-radius:50%; color:#fff; font-size:.78rem; font-weight:800;
  display:inline-flex; align-items:center; justify-content:center; }}
.ri-arrow {{ color:#A9B1AC; font-size:1.2rem; }}
@media (max-width: 900px) {{ .ri-cmp, .ri-gets {{ grid-template-columns: 1fr; }} .ri-arrow {{ display:none; }} }}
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


# ---------------------------------------------------------------- 12/14 대화 재료 (주제별)
# tut_deep: 소크라테스 문답 — (단계 이름, 튜터 질문, 내 답) 세 단계 + 마지막 확인
EX2 = {
    "rates": dict(
        tut_long="실질금리는 명목금리에서 기대 인플레이션율을 뺀 값으로, 돈의 실제 구매력 변화를 나타냅니다. 피셔 방정식에 따르면…",
        tut_next="‘실질금리 마이너스’ 뉴스 봤는데, 이게 좋은 거야 나쁜 거야?",
        tut_deep=[("쉬운 상황", "예금 이자가 4%인데 물가가 5% 올랐어요. 1년 뒤 내 돈으로 살 수 있는 라면은 늘었을까요?",
                   "이자를 받았으니까 늘었죠?"),
                  ("숫자 바꾸기", "라면이 1,000원 → 1,050원이 됐어요. 10만 원이 10만 4천 원이 되면 몇 개 살 수 있죠?",
                   "…99개? 오히려 줄었네요."),
                  ("실제 뉴스 상황", "그럼 ‘기준금리 3.5% 동결, 물가 4%’ 뉴스라면, 예금만 하는 사람은 이득일까요?",
                   "이자에서 물가를 빼 봐야 하는구나. -0.5%니까 손해예요!")],
        tut_ok="정확해요. 방금 스스로 ‘실질금리’를 정의했어요. 이자 − 물가.",
        adv_after="1주차는 아는 내용이라 건너뛰고, 시간이 안 맞아서 밀렸어…",
        ex_topic="금리", ex_opts=["① 예금 이자가 없다", "② 이자보다 물가가 더 올랐다", "③ 기준금리가 내렸다"], ex_pick="②",
        ex_after="Q3 저번에 찍어서 맞힌 건데… 실질금리가 뭐였지?",
        rm_text="기준금리는 한국은행 금융통화위원회가 정하는 정책금리로, 시중 금리의 기준이 되며 통화정책의 핵심 수단으로…",
        rm_interest="축구", rm_q="그럼 발표도 전에 주가가 먼저 움직이는 건 왜야?",
        rm_aha="아, 감독들이 규칙 바뀔 걸 미리 알고 전술을 바꾸는 거구나!",
        lib_q="금리 오르면 주식은 왜 떨어져?"),
    "derivative": dict(
        tut_long="미분은 함수의 순간 변화율을 구하는 연산으로, 극한 lim(h→0) [f(x+h) − f(x)] / h 로 정의됩니다. 이를 도함수라 하며…",
        tut_next="f′(2) = 0 이면… 뭐가 0이라는 거야?",
        tut_deep=[("쉬운 상황", "100km를 2시간에 갔어요. 평균 속도는요?", "50km/h요."),
                  ("조건 바꾸기", "중간에 신호에 1분 멈췄다면, 그 순간 속도계는요?", "0이요… 평균이랑 다르네요."),
                  ("그래프 상황", "그럼 거리-시간 그래프에서 ‘그 순간 속도’는 어디를 보면 될까요?",
                   "그 점에서 아주 짧은 구간의 기울기요! 그게 미분이구나.")],
        tut_ok="맞아요. 방금 스스로 ‘순간 변화율’을 정의했어요.",
        adv_after="1주차는 이미 아는 공식이라 건너뛰고, 시간이 안 맞아서 밀렸어…",
        ex_topic="미분", ex_opts=["① 함수값이 0이다", "② 그 점의 기울기가 0이다", "③ 그래프가 끊겼다"], ex_pick="②",
        ex_after="f′(2) = 0 문제, 저번에 찍어서 맞힌 건데…",
        rm_text="미분은 함수의 순간 변화율로, 평균 변화율에서 구간의 길이를 0으로 보내는 극한으로 정의되며…",
        rm_interest="레이싱 게임", rm_q="그럼 속도계가 0인데 계속 달리는 건 말이 돼?",
        rm_aha="아, 멈춘 그 순간만 0이고 앞뒤로는 움직일 수 있구나!",
        lib_q="미분 쉽게 알려 줘"),
    "english": dict(
        tut_long="스몰토크를 잘하려면 1) 개방형 질문을 하고 2) 상대의 말에 공감하며 3) 공통점을 찾아 대화를 이어 가세요. 예를 들어…",
        tut_next="(실제 대화) “How was your weekend?” — “Good.” …(정적)",
        tut_deep=[("쉬운 상황", "‘How was your weekend?’에 ‘Good.’이라고 하면, 상대는 뭘 더 말할 수 있을까요?",
                   "음… 할 말이 없겠네요."),
                  ("상황 바꾸기", "그럼 한 문장만 더 붙인다면요?", "Good! I went hiking."),
                  ("더 어려운 상황", "상대가 등산에 관심 없는 사람이라면, 대화를 이어 가려면?",
                   "…How about you? 되물으면 공이 넘어가는구나!")],
        tut_ok="바로 그거예요. 대답 + 한마디 + 되묻기.",
        adv_after="1주차는 인사 표현이라 건너뛰고, 시간이 안 맞아서 밀렸어…",
        ex_topic="스몰토크", ex_opts=["① Good.", "② Good, I went hiking. How about you?", "③ Yes."], ex_pick="②",
        ex_after="되묻기 문제, 저번엔 감으로 맞힌 건데…",
        rm_text="스몰토크는 가벼운 일상 대화로, 상대와 관계를 시작하고 분위기를 부드럽게 하는 역할을 하며…",
        rm_interest="배드민턴", rm_q="그럼 상대가 공을 이상하게 보내면(엉뚱한 질문) 어떡해?",
        rm_aha="아, 받아서 내 쪽 얘기로 바꿔 넘기면 되는구나!",
        lib_q="영어 스몰토크 잘하는 법"),
    "japanese": dict(
        tut_long="です는 명사·な형용사 뒤에, ます는 동사의 ます형(연용형) 뒤에 붙는 정중어입니다. 1그룹 동사는 う단을 い단으로…",
        tut_next="‘가요’는… 行くです? 行きます?",
        tut_deep=[("쉬운 상황", "선배에게 ‘나는 학생이야(学生だ)’를 정중하게 말하면?", "学生です。"),
                  ("상황 바꾸기", "‘내일 학교에 가(行く)’는요?", "行くです…?"),
                  ("더 어려운 상황", "学生은 이름(명사), 行く는 움직임(동사)이에요. 움직임 뒤에는 뭐가 붙었죠?",
                   "ます! 行きます. 명사엔 です, 동사엔 ます구나.")],
        tut_ok="정확해요. 붙는 자리를 스스로 찾았어요.",
        adv_after="1주차는 히라가나라 건너뛰고, 시간이 안 맞아서 밀렸어…",
        ex_topic="일본어 존댓말", ex_opts=["① 行くです", "② 行きます", "③ 行きだ"], ex_pick="②",
        ex_after="行きます 문제, 저번엔 감으로 맞힌 건데…",
        rm_text="です·ます체는 일본어의 정중체로, 상대에 대한 존중을 나타내며 공식적인 자리에서 사용되고…",
        rm_interest="게임", rm_q="그럼 친한 선배한테도 대회 모드를 써야 해?",
        rm_aha="아, 상대랑 얼마나 가까운지 보고 모드를 고르는 거구나!",
        lib_q="일본어 존댓말 정리"),
}


def _custom2(title: str) -> dict:
    return dict(
        tut_long=f"{title}의 정의는 다음과 같습니다. 핵심 개념은 세 가지로 정리할 수 있으며…",
        tut_next=f"{title}, 어제 읽었는데 이 문제엔 어떻게 쓰는 거지?",
        tut_deep=[("쉬운 상황", "이 상황이면 어떻게 될 것 같아요?", "음… 이렇게요?"),
                  ("조건 바꾸기", "그럼 조건을 하나 바꾸면요?", "어, 그럼 달라지네요."),
                  ("복잡한 상황", "실제로 이런 일이 생기면 무엇부터 봐야 할까요?", "아, 그래서 이걸 먼저 봐야 하는구나!")],
        tut_ok="맞아요. 스스로 핵심을 찾았어요.",
        adv_after="1주차는 아는 내용이라 건너뛰고, 시간이 안 맞아서 밀렸어…",
        ex_topic=title, ex_opts=["① 보기 1", "② 보기 2", "③ 보기 3"], ex_pick="②",
        ex_after="저번에 찍어서 맞힌 문제인데…",
        rm_text=f"{title}의 교과서 정의를 조금 쉽게 풀어 쓴 설명…", rm_interest="내 관심사",
        rm_q="그럼 이런 경우는?", rm_aha="아, 그래서 그런 거구나!", lib_q=f"{title} 정리")


def _ex2() -> dict:
    ss = st.session_state
    key = ss.get("topic_key") or "rates"
    if key == "custom":
        title = (ss.get("topic_custom") or "").strip()
        return {**_ex(), **(_custom2(title) if title else EX2["rates"])}
    return {**_ex(), **EX2.get(key, EX2["rates"])}


def _chip(text: str, ok: bool) -> str:
    bg, fg = OK if ok else NO
    return f'<span style="background:{bg};color:{fg}">{text} · {"이해" if ok else "헷갈림"}</span>'


# ---------------------------------------------------------------- 대화 조각
def _me(t: str) -> str:
    return f'<div class="ri-b me">{t}</div>'


def _ai(t: str, lv: tuple[int, str] | None = None, cls: str = "") -> str:
    tag = (f'<span class="ri-lv l{lv[0]}">{lv[0]}단계 · {lv[1]}</span>' if lv else "")
    return f'<div class="ri-b ai {cls}">{tag}{t}</div>'


def _long(t: str) -> str:
    return f'<div class="ri-b ai long">{t}</div>'


def _sep(t: str) -> str:
    return f'<div class="ri-sep"><span>{t}</span></div>'


def _ok(t: str, c: str) -> str:
    return f'<div class="ri-b ai ok" style="border-color:{c}55">{I("circle-check", 15, c)}<span>{t}</span></div>'


def _rowsx(items: list[tuple[str, str]], c: str, mile: str | None = None) -> str:
    out = "".join(f'<div class="ri-row"><b style="color:{c}">{a}</b><span>{b}</span></div>' for a, b in items)
    if mile:
        out += f'<div class="ri-mile" style="color:{c}">{I("flag", 13, c)}<span>{mile}</span></div>'
    return f'<div class="ri-b ai doc">{out}</div>'


HEAD = {
    "advisor": ("먼저 묻고 설계하는 면담", "내 목표·시간·출발점에 맞춘 강의계획서",
                "‘계획 짜 줘’ 한 줄이면 누구나 같은 계획을 받아요. 지도교수처럼 먼저 물어보게 하면, 내 시간 안에 딱 맞는 계획이 나와요."),
    "librarian": ("검색 대신, 내가 고른 자료로", "믿을 자료만 넣고, 학습물은 AI가",
                  "아무 블로그나 찾아 읽는 대신 영상·강의·책·교재를 노트북 하나에 넣으면, 듣고 보는 학습물로 바뀌어요."),
    "tutor": ("소크라테스 문답법", "답을 주는 대신, 질문으로 스스로 답에 닿게",
              "쉬운 상황에서 시작해 조건을 바꾸고, 실제 뉴스처럼 복잡한 상황까지 질문이 점점 깊어져요. 막히는 지점이 곧 내가 모르는 곳이에요."),
    "examiner": ("점수보다 확인", "맞혔는지보다, 확실히 아는지 남기는 시험",
                 "흔한 오해로 만든 보기로 묻고, 맞혀도 ‘긴가민가’로 표시한 문제까지 오답·정리 노트로 남겨요."),
    "roommate": ("내 관심사로 바꾸는 설명", "교과서 설명 대신, 내가 좋아하는 장면으로",
                 "같은 설명을 쉽게 다시 듣는 대신 축구·게임·요리처럼 내 관심사에 빗대고, 비유가 안 맞는 곳까지 짚어요."),
}


def _content(key: str) -> dict:
    c = C[key]
    e = _ex2()
    if key == "tutor":
        deep = "".join(_ai(q, (k, lv)) + _me(a) for k, (lv, q, a) in enumerate(e["tut_deep"], 1))
        return dict(
            left=("바로 받는 정답", "물어보면 설명이 바로 나와요",
                  _me(e["tut_ask"]) + _long(e["tut_long"]) + _me("오케이 ㅇㅋ") + _sep("다음 날") + _me(e["tut_next"])
                  + _long(e["tut_long"]) + _me("어제 본 설명이랑 똑같네… 그래서 결국 뭐라는 거지?"),
                  ["읽고 끝", "이해했는지 모름", "다음 날 다시 막힘"]),
            right=("질문으로 깊어지는 문답", "튜터가 답 대신, 점점 어려운 질문을",
                   _me(e["tut_ask"]) + deep + _ok(e["tut_ok"], c),
                   ["쉬움 → 숫자 바꾸기 → 실제 상황", "내 말로 정의하게 됨", "막힌 곳이 드러남"]),
            win="내 AI · 소크라테스 튜터 규칙",
            flow=["질문 하나 던지기", "점점 깊어지는 질문에 답하기", "이해도 진단 받고, 같은 규칙을 내 AI에"])
    if key == "advisor":
        gen = _rowsx([(f"{i}주", w) for i, w in enumerate(e["adv_generic"], 1)], "#8C948F")
        mine = _rowsx([(f"{i}주", w) for i, w in enumerate(e["adv_weeks"], 1)], c, e["adv_mile"])
        return dict(
            left=("누구나 받는 계획표", "한 줄 부탁하면 바로 나와요",
                  _me(e["adv_ask"]) + gen + _sep("2주 뒤") + _me(e["adv_after"]),
                  ["내 시간은 모름", "아는 것도 처음부터", "끝났는지 확인 못 함"]),
            right=("먼저 묻고 짜는 강의계획서", "지도교수가 목표·출발점·시간부터 물어요",
                   _me(e["adv_ask"]) + _ai("왜 공부하고 싶어요? 이미 아는 용어는요?")
                   + _me(e["adv_profile"].split(" · ")[0] + " · " + e["adv_profile"].split(" · ")[1])
                   + _ai("일주일에 언제, 얼마나 시간이 나요?") + _me(e["adv_profile"].split(" · ")[-1])
                   + mine + _ok("시간 안에 딱 맞췄어요. 주가 끝나면 달성 기준으로 확인해요.", c),
                   ["내 시간 안에 딱 맞게", "아는 건 짧게 복습", "주마다 달성 기준"]),
            win="내 AI · 지도교수 면담 규칙",
            flow=["면담 질문에 답하기", "강의계획서·시간표 받기", "같은 면담 규칙을 내 AI에"])
    if key == "examiner":
        opts = "".join(f'<div class="ri-opt{" on" if o.startswith(e["ex_pick"]) else ""}">{o}</div>' for o in e["ex_opts"])
        return dict(
            left=("채점하고 끝나는 시험", "문제 받고, 풀고, 점수 보고",
                  _me(f"{e['ex_topic']} 문제 10개 내 줘") + _long("1. … 2. … 3. … (10문항)")
                  + _ai('<b style="font-size:1.1rem">7 / 10</b> 정답은 1-③, 2-①, 3-② …') + _me("70점이네, 됐다")
                  + _sep("시험 당일") + _me(e["ex_after"]),
                  ["찍어서 맞힌 것도 ‘아는 것’으로", "틀린 이유는 그냥 잊음"]),
            right=("확실히 아는지까지 남기는 시험", "맞혀도 ‘긴가민가’면 노트에",
                   _ai(e["ex_q3"]) + f'<div class="ri-opts">{opts}</div>'
                   + _me(f'{e["ex_pick"]} &nbsp;<span class="ri-flag">긴가민가</span>')
                   + _ai(f"맞혔어요. 그래도 ‘긴가민가’라 노트에 남길게요. <b>{e['ex_note'][0]}</b> — {e['ex_note'][2]}")
                   + f'<div class="ri-file">{I("file-type-pdf", 24, c)}<div>오답·정리 노트.pdf<small>틀린 문제 · 긴가민가했던 문제 · 개념 정리</small></div></div>',
                   ["흔한 오해로 만든 보기", "긴가민가까지 기록", "정리 노트 파일"]),
            win="내 AI · 시험관 규칙",
            flow=["채팅에서 시험 보기 (긴가민가하면 표시·메모)", "오답·정리 노트 파일 받기", "같은 출제 규칙을 내 AI에"])
    if key == "roommate":
        return dict(
            left=("한 번 더 듣는 교과서 설명", "‘쉽게 다시 설명해 줘’",
                  _me(e["rm_ask"]) + _long(e["rm_text"]) + _me("음… 아까랑 비슷한데?") + _sep("일주일 뒤") + _me("뭐였더라…"),
                  ["비슷한 말의 반복", "금방 잊음"]),
            right=("내 관심사로 바꾼 비유", f"‘나 {e['rm_interest']} 좋아해’ 한마디면",
                   _me(f"나 {e['rm_interest']} 좋아해. 그걸로 설명해 줘") + _ai(e["rm_lines"][0])
                   + _me(e["rm_q"]) + _ai(e["rm_lines"][1]) + _me(e["rm_aha"])
                   + _ok("그거야! 정리하면 " + ", ".join(f"{x} {y}" for x, y in e["rm_map"]) + ".", c),
                   ["비유 → 개념 연결", "궁금한 걸 바로 물어봄", "안 맞는 곳까지"]),
            win="룸메이트와 대화",
            flow=["개념 · 내 관심사 · 궁금한 것 고르기", "비유·연결표·한계 받기", "같은 룸메이트 규칙을 내 AI에"])
    if key == "librarian":
        res = "".join(f'<div class="ri-sr"><small>{d}</small>{t}</div>' for d, t in [
            ("블로그 · 2019", "금리와 주식 총정리 (광고 포함)"), ("영상 · 조회수 3만", "3분 만에 이해하는 금리"),
            ("카페 질문글", "이거 맞나요? 금리 오르면…")])
        src = "".join(f'<span>{I(ic, 13, c)}{t}</span>' for ic, t in
                      [("video-play", "〈자본주의〉 다큐"), ("video-play", "〈주식의 시대〉 요약"), ("file-type-pdf", "경제학원론 PDF"), ("school", "강의 자료")])
        mats = "".join(f'<div class="ri-mat">{I(ic, 16, c)}<b>{t}</b><small>{d}</small></div>' for ic, t, d in
                       [("headphones", "팟캐스트", "2편 · 23분·2분"), ("sitemap", "마인드맵", "개념 관계"), ("photo", "인포그래픽", "흐름 한 장")])
        return dict(
            left=("검색해서 아무 자료", "검색창에 묻고 하나씩 열어 보기",
                  _me(e["lib_q"]) + f'<div class="ri-b ai doc">{res}</div>' + _me("뭐부터 보지… 다 다른 말 하네") + _sep("한 시간 뒤")
                  + _me("탭만 열 개…"),
                  ["출처가 제각각", "어디부터 볼지 모름"]),
            right=("내가 고른 자료로 만든 학습물", "자료를 넣으면 듣고·보는 학습물로",
                   f'<div class="ri-srcs">{src}</div>' + _me("이 네 개로 출근길에 들을 거 만들어 줘")
                   + _ai("소스 네 개로 만들었어요.") + f'<div class="ri-mats">{mats}</div>'
                   + _me("운전하면서 팟캐스트로 듣고, 저녁에 마인드맵으로 정리할게"),
                   ["내가 고른 자료만", "듣기·보기로 생활 속에서"]),
            win="Gemini Notebook · 내 노트북",
            flow=["주제 고르고 소스 보기", "만들어 둔 팟캐스트·마인드맵·인포그래픽 보기", "같은 노트북 만드는 법을 내 AI에"])
    return {}


def _win(body: str, title: str) -> str:
    """AI 채팅 앱 창처럼: 위 막대(점 세 개 + 제목) · 대화 · 아래 입력칸."""
    return (f'<div class="ri-win"><div class="ri-win-top"><i></i><i></i><i></i><span>{title}</span></div>'
            f'<div class="ri-stage">{body}</div><div class="ri-win-in">메시지를 입력하세요<b></b></div></div>')


def render(key: str) -> None:
    """역할 소개: 머리말 · 두 대화 비교 · 체험 흐름"""
    d = _content(key)
    if not d:
        return
    c = C[key]
    kick, h, lead = HEAD[key]
    (lt, ls, lm, lc), (rt, rs, rm, rc) = d["left"], d["right"]
    head = (f'<div class="ri-head"><div class="k" style="color:{c}">{kick}</div><div class="h">{h}</div>'
            f'<p>{lead}</p></div>')
    cmp_html = ('<div class="ri-cmp">'
                f'<div class="ri-side l"><div class="ri-lab"><span class="pill">보통은</span></div><div class="ri-t">{lt}</div>'
                f'<div class="ri-s">{ls}</div>{_win(lm, "AI 채팅")}'
                f'<div class="ri-chips">{"".join(f"<span>{x}</span>" for x in lc)}</div></div>'
                f'<div class="ri-side r" style="border-color:{c}55;background:{c}0A"><div class="ri-lab">'
                f'<span class="pill" style="background:{c}">이 활용법</span></div><div class="ri-t">{rt}</div>'
                f'<div class="ri-s">{rs}</div>{_win(rm, d["win"])}'
                f'<div class="ri-chips">{"".join(f"<span>{x}</span>" for x in rc)}</div></div></div>')
    steps = "".join(f'<div class="ri-step"><i style="background:{c}">{n}</i><span>{t}</span></div>'
                    + ('<div class="ri-arrow">›</div>' if n < len(d["flow"]) else "")
                    for n, t in enumerate(d["flow"], 1))
    flow = (f'<div class="ri-flow2"><div class="ri-flow-h">{I("keyboard-off", 16, T["muted"])}'
            f'<span>긴 프롬프트를 몰라도 돼요 · 체험은 이렇게</span></div><div class="ri-steps">{steps}</div></div>')
    st.markdown(re.sub(r"\n\s*", " ", CSS + head + cmp_html + flow), unsafe_allow_html=True)


def render_auto(key: str) -> None:
    render(key)
