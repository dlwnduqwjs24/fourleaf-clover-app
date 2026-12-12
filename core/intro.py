"""역할 페이지 첫머리: '이 활용법이 뭐가 다른지'를 그림으로.
① 두 방식 나란히(그림 2단) ② 프롬프트 없이 여기서 체험 → 가져가기 한 줄 ③ 얻는 것(작은 그림 3개)."""
from __future__ import annotations

import re

import streamlit as st

from core import data, ui

T, I, C = ui.TOKENS, ui.icon, ui.ROLE_COLORS

CSS = f"""
<style>
.ri-cmp {{ display:grid; grid-template-columns: 1fr 1fr; gap:14px; margin: 4px 0 14px; }}
.ri-side {{ border-radius:22px; padding:20px 22px 18px; word-break: keep-all; }}
.ri-side.l {{ background:#fff; border:1px solid {T['border']}; }}
.ri-side.r {{ border:1.5px solid; }}
.ri-lab {{ display:flex; align-items:center; gap:8px; }}
.ri-lab .pill {{ font-size:.72rem; font-weight:800; border-radius:999px; padding:2px 9px; }}
.ri-side.l .pill {{ background:{T['soft']}; color:{T['muted']}; }}
.ri-side.r .pill {{ color:#fff; }}
.ri-t {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:800; font-size:1.25rem; margin:8px 0 2px; color:{T['text']}; }}
.ri-side.l .ri-t {{ color:#6B746E; }}
.ri-s {{ font-size:.84rem; color:{T['muted']}; margin-bottom:12px; }}
.ri-stage {{ background:{T['soft']}; border-radius:16px; padding:14px; min-height:170px; }}
.ri-side.r .ri-stage {{ background:#fff; }}
.ri-b {{ font-size:.82rem; line-height:1.45; border-radius:4px 12px 12px 12px; padding:7px 10px; margin:0 0 6px; max-width:88%; width:fit-content; }}
.ri-b.ai {{ background:#fff; border:1px solid {T['border']}; }}
.ri-side.r .ri-b.ai {{ background:{T['soft']}; border:none; }}
.ri-b.me {{ margin-left:auto; border-radius:12px 4px 12px 12px; background:{T['primary']}; color:#fff; }}
.ri-bar {{ height:8px; border-radius:4px; background:#E4E1D7; margin:6px 0; }}
.ri-row {{ display:flex; align-items:center; gap:8px; font-size:.8rem; padding:5px 0; border-bottom:1px dashed {T['border']}; }}
.ri-row:last-child {{ border-bottom:none; }}
.ri-row b {{ font-weight:800; min-width:34px; }}
.ri-row .fl {{ margin-left:auto; display:inline-flex; align-items:center; gap:3px; font-size:.72rem; font-weight:700; }}
.ri-chips {{ display:flex; flex-wrap:wrap; gap:6px; margin-top:12px; }}
.ri-chips span {{ display:inline-flex; align-items:center; gap:4px; font-size:.76rem; font-weight:700; border-radius:999px; padding:3px 10px; }}
.ri-side.l .ri-chips span {{ background:#F6E7E4; color:#B4412F; }}
.ri-side.r .ri-chips span {{ background:{T['lime']}; color:{T['primary']}; }}
.ri-file {{ display:flex; align-items:center; gap:10px; background:#fff; border:1px solid {T['border']}; border-radius:12px;
  padding:9px 12px; margin-top:8px; font-size:.82rem; font-weight:700; }}
.ri-file small {{ display:block; font-weight:500; color:{T['muted']}; font-size:.72rem; }}
/* 한 줄 흐름 */
.ri-flow {{ display:flex; align-items:center; gap:10px; background:{T['primary']}; color:#E3EEE6; border-radius:18px;
  padding:14px 18px; margin: 0 0 14px; flex-wrap:wrap; word-break: keep-all; }}
.ri-flow .no {{ display:inline-flex; align-items:center; gap:6px; font-size:.82rem; color:#B9CFC1; text-decoration: line-through;
  text-decoration-color:#D9483B; }}
.ri-flow .st {{ display:inline-flex; align-items:center; gap:7px; font-size:.88rem; font-weight:700; color:#fff; }}
.ri-flow .st i {{ font-style:normal; width:22px; height:22px; border-radius:50%; background:{T['lime']}; color:{T['primary']};
  display:inline-flex; align-items:center; justify-content:center; font-size:.75rem; font-weight:800; }}
.ri-flow .ar {{ color:#7FA08D; }}
/* 얻는 것 */
.ri-gets-h {{ font-size:.8rem; font-weight:800; color:{T['primary']}; letter-spacing:.03em; margin: 2px 0 8px; }}
.ri-gets {{ display:grid; grid-template-columns: repeat(3,1fr); gap:12px; margin-bottom: 16px; }}
.ri-get {{ background:#fff; border:1px solid {T['border']}; border-radius:18px; padding:12px 14px 14px; word-break: keep-all; }}
.ri-get .mini {{ background:{T['soft']}; border-radius:12px; height:86px; padding:10px 12px; overflow:hidden; margin-bottom:10px; }}
.ri-get .gt {{ font-weight:800; font-size:.92rem; color:{T['text']}; }}
.ri-get .gd {{ font-size:.8rem; color:{T['muted']}; line-height:1.45; margin-top:2px; }}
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


def _content(key: str) -> dict:
    c = C[key]
    if key == "advisor":
        return dict(
            left=("누구나 받는 계획표", "‘금리 공부 계획 짜 줘’ 한 줄 부탁",
                  '<div class="ri-b me">금리 공부 계획 짜 줘</div>'
                  + _rows([("1주", "금리의 기초"), ("2주", "금리와 경제"), ("3주", "금리와 시장"), ("4주", "총정리")]),
                  ["내 시간은 모름", "아는 것도 처음부터", "끝났는지 확인 못 함"]),
            right=("나만 받는 강의계획서", "지도교수가 먼저 묻고 설계",
                   '<div class="ri-b ai">목표가 뭐예요? 아는 용어는요? 주 며칠, 몇 시간 돼요?</div>'
                   '<div class="ri-b me">주식 뉴스 이해 · 기준금리 앎 · 주 3일 40분</div>'
                   + _rows([("1주", "기준금리가 뭐길래"), ("2주", "금리와 주가")], c, flag=True),
                   ["시간 안에 딱 맞게", "아는 건 복습으로", "주마다 달성 기준"]),
            flow=["질문 6개에 답하기", "강의계획서·시간표 받기", "같은 프롬프트로 내 AI에서 이어 쓰기"],
            gets=[("주차별 커리큘럼", "무엇을 어떤 순서로 배울지 주마다 정리돼요.",
                   _rows([("1주", "기준금리"), ("2주", "금리와 주가")], c)),
                  ("주마다 달성 기준", "‘이걸 할 수 있으면 다음 주로’ 기준이 붙어요.",
                   f'<div style="display:flex;gap:8px;align-items:center;font-size:.78rem;font-weight:700;color:{c}">'
                   f'{I("flag", 26, c)}<span>기준금리가 오르면 예금·대출 금리가 어떻게 되는지 한 문장으로</span></div>'),
                  ("요일별 공부 시간표", "주 며칠·몇 시간에 맞춰 요일마다 할 일을 나눠요.", _grid([0, 2, 4], c))])
    if key == "tutor":
        return dict(
            left=("바로 받는 정답", "‘실질금리가 뭐야?’ 하고 설명 받기",
                  '<div class="ri-b me">실질금리가 뭐야?</div><div class="ri-b ai" style="width:92%">' + _bars(4) + '</div>',
                  ["읽고 끝", "이해했는지 모름", "다음 날 기억 안 남"]),
            right=("질문으로 찾는 빈틈", "튜터가 답 대신 질문을 3번",
                   '<div class="ri-b ai">이자 4%, 물가 5%면 내 돈은 늘어난 걸까요?</div>'
                   '<div class="ri-b me">늘었죠?</div>'
                   '<div class="ri-b ai">그 돈으로 살 수 있는 물건 수는요?</div>',
                   ["헷갈림 발견: 명목 vs 실질", "맞히면 더 어려운 상황"]),
            flow=["튜터 질문에 답하기 (3번)", "헷갈린 지점 진단 받기", "같은 튜터 규칙을 내 AI에"],
            gets=[("질문 3번", "맞히면 더 어려운 상황, 틀리면 더 쉬운 예로 다시 물어요.",
                   f'<div class="ri-b ai" style="font-size:.7rem">질문 1 · 쉬운 상황</div>'
                   f'<div class="ri-b ai" style="font-size:.7rem;margin-left:12px">질문 2 · 숫자 바꾸기</div>'
                   f'<div class="ri-b ai" style="font-size:.7rem;margin-left:24px">질문 3 · 뉴스 장면</div>'),
                  ("헷갈린 지점 진단", "개념마다 이해했는지, 어디서 막혔는지 표시돼요.",
                   f'<div class="ri-chips" style="margin:0"><span style="background:#E6F4EC;color:#16946A">기준금리 · 이해</span>'
                   f'<span style="background:#FDEDEA;color:#B4412F">실질금리 · 헷갈림</span>'
                   f'<span style="background:#E6F4EC;color:#16946A">명목금리 · 이해</span></div>'),
                  ("다음에 할 일", "헷갈린 곳만 골라 다시 볼 자료와 순서를 알려 줘요.",
                   f'<div class="ri-row">{I("square-check", 14, c)}<span>실질금리 예시 다시 보기</span></div>'
                   f'<div class="ri-row">{I("square", 14, "#9AA39D")}<span>Examiner로 확인하기</span></div>')])
    if key == "examiner":
        return dict(
            left=("채점하고 끝나는 시험", "문제 풀고 점수 확인",
                  f'<div style="font-family:Clover Display,Pretendard;font-size:2rem;font-weight:800;color:#8C948F">7 / 10</div>'
                  + _bars(3, (80, 64, 72)),
                  ["왜 틀렸는지 모름", "헷갈렸던 건 그냥 잊음"]),
            right=("헷갈림까지 남기는 시험", "AI 채팅에서 시험 보고, 노트는 파일로",
                   f'<div class="ri-b ai">Q3. 실질금리가 마이너스라는 뜻은?</div>'
                   f'<div class="ri-b me">② … {I("flag", 12, "#fff")} 헷갈림</div>'
                   f'<div class="ri-file">{I("file-type-pdf", 24, c)}<div>오답·정리 노트.pdf<small>헷갈린 개념 설명 · 상황 예시 · 정리</small></div></div>',
                   ["흔한 오해로 만든 보기", "헷갈림 표시", "정리 노트 파일"]),
            flow=["AI 채팅에서 시험 보기", "오답·정리 노트 파일 받기", "같은 출제 규칙을 내 AI에"],
            gets=[("채팅으로 보는 시험", "AI에게 시험을 내 달라고 했을 때처럼, 대화 안에서 풀어요.",
                   f'<div class="ri-b ai" style="font-size:.7rem">Q1. 기준금리가 오르면…</div>'
                   f'<div class="ri-b me" style="font-size:.7rem">③</div>'),
                  ("헷갈림 노트", "헷갈린 개념마다 설명·상황 예시·한 줄 정리가 붙어요.",
                   f'<div style="font-size:.74rem;line-height:1.5"><b style="color:{c}">실질금리</b><br>설명 · 예: 이자 4% / 물가 5%<br>정리: 이자 − 물가</div>'),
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
                  '<div class="ri-b me">기준금리 다시 설명해 줘</div><div class="ri-b ai" style="width:92%">' + _bars(3) + '</div>',
                  ["비슷한 말의 반복", "금방 잊음"]),
            right=("내 관심사로 바꾼 비유", "축구·게임·요리·음악 중 고르기",
                   '<div class="ri-b ai">기준금리는 리그 전체의 ‘공식 규칙’ 같아. 바뀌면 모든 팀 전술이 바뀌지.</div>'
                   '<div class="ri-b ai">단, 규칙과 달리 금리는 시장이 미리 예상해서 움직여.</div>',
                   ["비유 → 개념 연결", "안 맞는 곳까지"]),
            flow=["관심사 고르기", "비유·연결·한계 받기", "같은 룸메이트 프롬프트를 내 AI에"],
            gets=[("관심사 비유", "내가 좋아하는 장면으로 개념을 설명해요.",
                   f'<div class="ri-b ai" style="font-size:.72rem">⚽ 리그 규칙이 바뀌면…</div>'),
                  ("비유와 개념 연결", "비유 속 무엇이 개념의 무엇인지 짝지어요.",
                   _rows([("규칙", "→ 기준금리"), ("전술", "→ 대출·투자")], c)),
                  ("비유의 한계", "비유가 안 맞는 곳을 짚어 오해를 막아요.",
                   f'<div style="font-size:.74rem;display:flex;gap:6px;align-items:center">{I("alert-triangle", 20, c)}'
                   f'<span>규칙과 달리, 금리는 미리 예상돼 움직여요</span></div>')])
    return {}


def render(key: str) -> None:
    """역할 소개: 두 방식 비교 그림 · 한 줄 흐름 · 얻는 것"""
    d = _content(key)
    if not d:
        return
    c = C[key]
    (lt, ls, lm, lc), (rt, rs, rm, rc) = d["left"], d["right"]
    flow = '<span class="ar">›</span>'.join(f'<span class="st"><i>{i}</i>{s}</span>' for i, s in enumerate(d["flow"], 1))
    gets = "".join(f'<div class="ri-get"><div class="mini">{m}</div><div class="gt">{t}</div><div class="gd">{g}</div></div>'
                   for t, g, m in d["gets"])
    html = (CSS + '<div class="ri-cmp">'
            f'<div class="ri-side l"><div class="ri-lab"><span class="pill">보통은</span></div><div class="ri-t">{lt}</div>'
            f'<div class="ri-s">{ls}</div><div class="ri-stage">{lm}</div>'
            f'<div class="ri-chips">{"".join(f"<span>{x}</span>" for x in lc)}</div></div>'
            f'<div class="ri-side r" style="border-color:{c}55;background:{c}0D"><div class="ri-lab">'
            f'<span class="pill" style="background:{c}">이 활용법</span></div><div class="ri-t">{rt}</div>'
            f'<div class="ri-s">{rs}</div><div class="ri-stage">{rm}</div>'
            f'<div class="ri-chips">{"".join(f"<span>{x}</span>" for x in rc)}</div></div></div>'
            f'<div class="ri-flow"><span class="no">{I("keyboard", 15, "#B9CFC1")} 긴 프롬프트 직접 쓰기</span>'
            f'<span class="ar">대신</span>{flow}</div>'
            f'<div class="ri-gets-h">이 체험에서 얻는 것</div><div class="ri-gets">{gets}</div>')
    st.markdown(re.sub(r"\n\s*", " ", html), unsafe_allow_html=True)


def render_auto(key: str) -> None:
    """처음엔 크게, 한 번 써 본 뒤에는 접어서."""
    if ui.role_done(key):
        with st.expander("이 활용법이 보통 방식과 뭐가 다른지 다시 보기"):
            render(key)
    else:
        render(key)
