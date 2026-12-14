"""여러 화면에서 같이 쓰는 덩어리: 분야 카드, 빵부스러기 길, 주제 카드, 교수진 카드."""
from __future__ import annotations

import streamlit as st

from core import art, data, ui

T = ui.TOKENS
I = ui.icon

CSS = f"""
<style>
/* 분야 카드 (카드 전체를 누르면 그 분야 체험 목록으로) */
.cat-card {{ background:#fff; border:1px solid {T['border']}; border-radius:12px; padding:22px 20px 18px; height:100%;
  transition: transform .15s ease, box-shadow .15s ease, border-color .15s ease; word-break: keep-all; }}
.cat-card .ic {{ width:46px; height:46px; border-radius:10px; display:flex; align-items:center; justify-content:center; }}
.cat-card .n {{ font-family:"Clover Display", Pretendard, sans-serif; font-weight:700; font-size:1.12rem; margin:14px 0 2px; color:{T['text']}; }}
.cat-card .n small {{ font-family: Pretendard, sans-serif; font-size:.78rem; font-weight:600; color:{T['muted']}; margin-left:4px; }}
.cat-card .d {{ font-size:.86rem; color:#4B5650; line-height:1.5; min-height:2.6em; }}
.cat-card ul {{ list-style:none; padding:0; margin:14px 0 0; border-top:1px dashed {T['border']}; }}
.cat-card li {{ font-size:.78rem; color:#A3AAA5; padding:6px 0 0; line-height:1.4; }}
.cat-card li.on {{ color:{T['primary']}; font-weight:700; }}
.cat-card .st {{ display:inline-block; margin-top:14px; font-size:.72rem; font-weight:800; border-radius:6px; padding:2px 9px; }}
.cat-card .st.on {{ background:{T['lime']}; color:{T['primary']}; }}
.cat-card .st.off {{ background:{T['soft']}; color:{T['muted']}; }}
.cat-card.big {{ padding:28px 26px 24px; }}
.cat-card.big .n {{ font-size:1.35rem; }}
.cat-card.big li {{ font-size:.86rem; }}
[class*="st-key-catcard_"] {{ position: relative; }}
[class*="st-key-catcard_"]:hover .cat-card {{ transform:none; border-color:{T['primary']}55;
  box-shadow: 0 6px 16px -10px rgba(16,24,40,.18); }}
[class*="st-key-catcard_"] [data-testid="stPageLink"] {{ position: static !important; }}
[class*="st-key-catcard_"] [data-testid="stPageLink"] a {{ position: absolute !important; inset: 0; opacity: 0; z-index: 2; }}
[class*="st-key-catcard_"] [data-testid="stElementContainer"]:has([data-testid="stPageLink"]) {{ position: static !important;
  height:0; margin:0; }}
/* 빵부스러기 길 */
.crumb {{ display:flex; align-items:center; gap:6px; font-size:.84rem; color:{T['muted']}; margin: 0 0 8px; flex-wrap: wrap; }}
.crumb b {{ color:{T['text']}; font-weight:700; }}
[class*="st-key-crumb_"] [data-testid="stPageLink"] a {{ padding:0 !important; }}
[class*="st-key-crumb_"] [data-testid="stPageLink"] p {{ font-size:.84rem; color:{T['muted']}; }}
.pg-h1 {{ font-family:"Clover Display", Pretendard, sans-serif; font-size:2.2rem; font-weight:700; letter-spacing:-0.02em;
  line-height:1.3; color:{T['text']}; margin: 4px 0 6px; word-break: keep-all; }}
.pg-lead {{ color:{T['muted']}; margin:0 0 24px; word-break: keep-all; font-size:1.02rem; }}
.sec-k {{ display:flex; align-items:center; gap:9px; font-size:.8rem; font-weight:800; color:{T['primary']};
  letter-spacing:.04em; margin:52px 0 8px; }}
.sec-k::before {{ content:""; width:18px; height:2px; background:{T['primary']}; }}
.sec-h {{ font-family:"Clover Display", Pretendard, sans-serif; font-size:1.55rem; font-weight:700; letter-spacing:-0.02em;
  margin:0 0 6px; color:{T['text']}; word-break: keep-all; }}
.sec-lead {{ color:{T['muted']}; margin:0 0 18px; word-break: keep-all; }}
</style>
"""


def css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def category_card_html(c: dict, big: bool = False) -> str:
    n_open = sum(e["status"] == "ready" for e in c["experiences"])
    items = "".join(f'<li class="{"on" if e["status"] == "ready" else ""}">{e["title"]}</li>' for e in c["experiences"])
    sub = f'<small>({c["sub"]})</small>' if c.get("sub") else ""
    badge = f'<span class="st on">{n_open}개 열림</span>' if n_open else '<span class="st off">준비 중</span>'
    size = 28 if big else 24
    ic = (f'<div class="ic" style="background:{c["color"]}17">{I(c["icon"], size, c["color"])}</div>')
    return (f'<div class="cat-card{" big" if big else ""}">{ic}<div class="n">{c["name"]}{sub}</div><div class="d">{c["one_line"]}</div>'
            f'{badge}<ul>{items}</ul></div>')


def category_cards(prefix: str, per_row: int | None = None, big: bool = False) -> None:
    """분야 카드들. 카드 어디를 눌러도 그 분야 체험 목록(views/category.py?c=…)으로 간다."""
    css()
    cats = data.categories()
    per_row = per_row or len(cats)
    for row in range(0, len(cats), per_row):
        chunk = cats[row:row + per_row]
        cols = st.columns(per_row, gap="small")
        for col, c in zip(cols, chunk):
            with col, st.container(key=f"catcard_{prefix}_{c['key']}"):
                st.markdown(category_card_html(c, big), unsafe_allow_html=True)
                st.page_link("views/category.py", label=f"{c['name']} 살펴보기", query_params={"c": c["key"]})


def crumb(parts: list[tuple[str, str | None, dict | None]], key: str) -> None:
    """빵부스러기 길: [(이름, 페이지 or None, query_params)]. 마지막은 지금 화면."""
    css()
    with st.container(horizontal=True, gap=None, vertical_alignment="center", key=f"crumb_{key}"):
        for i, (label, page, qp) in enumerate(parts):
            if page:
                st.page_link(page, label=label, query_params=qp)
                st.markdown(f'<span style="color:#B7BDB9;margin:0 6px">›</span>', unsafe_allow_html=True)
            else:
                st.markdown(f'<span style="font-size:.84rem;font-weight:700;color:{T["text"]}">{label}</span>',
                            unsafe_allow_html=True)


# ---------------------------------------------------------------- Roommate 비유 노트 카드 (12/14: 글만 → 노트 카드)
AN_CSS = f"""
<style>
.an {{ border:1px solid {T['border']}; border-radius:12px; overflow:hidden; background:#fff; margin:6px 0 14px; word-break: keep-all; }}
.an-h {{ display:flex; justify-content:space-between; align-items:center; gap:10px; padding:12px 18px; border-bottom:1px solid {T['border']};
  background:#FAFBFA; font-size:.78rem; color:{T['muted']}; font-weight:700; }}
.an-h .chip {{ background:#fff; border:1px solid {T['border']}; border-radius:6px; padding:2px 8px; color:{T['text']}; margin-left:6px; }}
.an-b {{ padding:18px 20px 6px; }}
.an-scene {{ display:flex; gap:12px; align-items:flex-start; background:#FFF8EB; border:1px solid #F3E2BF; border-radius:8px;
  padding:12px 14px; margin-bottom:14px; }}
.an-scene b {{ display:block; font-size:.72rem; color:#B26F05; letter-spacing:.03em; margin-bottom:2px; }}
.an-scene div {{ font-size:.9rem; color:#4A3A1C; line-height:1.5; }}
.an-text {{ font-size:1rem; line-height:1.75; color:#25302B; margin-bottom:16px; }}
.an-k {{ font-size:.76rem; font-weight:800; color:{T['muted']}; letter-spacing:.03em; margin:4px 0 8px; }}
.an-map {{ display:grid; grid-template-columns: 1fr 28px 1fr; gap:6px 0; align-items:center; margin-bottom:16px; }}
.an-map .a, .an-map .c {{ border:1px solid {T['border']}; border-radius:8px; padding:8px 12px; font-size:.88rem; min-height:38px;
  display:flex; align-items:center; }}
.an-map .a {{ background:#FFF8EB; border-color:#F3E2BF; }}
.an-map .c {{ background:{T['primary_soft']}; border-color:{T['mint']}; font-weight:600; }}
.an-map .ar {{ text-align:center; color:#9AA6A0; }}
.an-map .hd {{ font-size:.72rem; font-weight:700; color:{T['muted']}; padding-left:2px; }}
.an-lim {{ border-top:1px dashed {T['border']}; padding:12px 0 14px; }}
.an-lim li {{ font-size:.88rem; line-height:1.6; color:#33403A; margin-bottom:4px; }}
.an-one {{ background:{T['primary']}; color:#fff; padding:14px 20px; display:flex; gap:12px; align-items:baseline; }}
.an-one span {{ font-size:.74rem; font-weight:700; color:#B9CFC1; white-space:nowrap; }}
.an-one b {{ font-size:1.08rem; line-height:1.5; }}
@media (max-width: 900px) {{ .an-map {{ grid-template-columns: 1fr; }} .an-map .ar {{ display:none; }} }}
</style>
"""


def analogy_card(r: dict, interest: str, concept: str) -> str:
    """관심사 비유 결과를 한 장짜리 노트 카드로: 장면 · 비유 · 연결표 · 안 맞는 곳 · 한 줄 요약."""
    esc = ui._esc
    rows = "".join(f'<div class="a">{esc(a)}</div><div class="ar">→</div><div class="c">{esc(b)}</div>' for a, b in r.get("mapping", []))
    lims = "".join(f"<li>{esc(x)}</li>" for x in r.get("limits", []))
    return (AN_CSS + f'<div class="an"><div class="an-h"><div>비유 노트<span class="chip">{esc(interest)}</span>'
            f'<span class="chip">{esc(concept)}</span></div><div>Roommate</div></div><div class="an-b">'
            f'<div class="an-scene">{I("bulb", 20, "#B26F05")}<div><b>장면</b>{esc(r.get("scene", ""))}</div></div>'
            f'<div class="an-text">{esc(r.get("analogy", ""))}</div>'
            f'<div class="an-k">비유와 개념 연결</div><div class="an-map"><div class="hd">비유 속에서는</div><div></div>'
            f'<div class="hd">실제 개념에서는</div>{rows}</div>'
            f'<div class="an-lim"><div class="an-k">이 비유가 안 맞는 곳</div><ul style="margin:0;padding-left:18px">{lims}</ul></div>'
            f'</div><div class="an-one"><span>한 줄 요약</span><b>{esc(r.get("one_liner", ""))}</b></div></div>')
