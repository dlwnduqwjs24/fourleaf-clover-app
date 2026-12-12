"""시험관의 '오답·정리 노트'를 PDF 파일로 만든다 (fpdf2 + 나눔스퀘어 네오, OFL)."""
from __future__ import annotations

from datetime import date
from pathlib import Path

from fpdf import FPDF

from core import data

FONTS = Path(__file__).resolve().parent.parent / "assets" / "fonts"
RED = (217, 72, 59)
GREEN = (19, 62, 45)
GRAY = (102, 112, 106)
SOFT = (242, 240, 232)


def new_pdf() -> "_Note":
    """한글: 나눔스퀘어 네오 / 일본어·그리스 문자 등은 Noto Sans CJK JP 일부(모두 OFL)로 대신 그린다"""
    pdf = _Note(format="A4")
    pdf.add_font("N", "", str(FONTS / "NanumSquareNeo-bRg.ttf"))
    pdf.add_font("N", "B", str(FONTS / "NanumSquareNeo-dEb.ttf"))
    pdf.add_font("J", "", str(FONTS / "NotoSansCJKjp-subset.otf"))
    pdf.set_fallback_fonts(["J"], exact_match=False)
    pdf.set_margins(18, 14, 18)
    pdf.set_auto_page_break(True, 16)
    return pdf


class _Note(FPDF):
    def header(self) -> None:
        self.set_font("N", "", 8)
        self.set_text_color(*GRAY)
        self.cell(0, 6, "네잎클로버 · Examiner 시험관 · 오답·정리 노트", align="R")
        self.ln(8)

    def footer(self) -> None:
        self.set_y(-12)
        self.set_font("N", "", 8)
        self.set_text_color(*GRAY)
        self.cell(0, 6, f"{self.page_no()}쪽 · AI가 만든 노트는 틀릴 수 있어요. 공식 자료로 한 번 더 확인하세요.", align="C")


def _h(pdf: _Note, text: str, color=GREEN) -> None:
    pdf.ln(3)
    pdf.set_font("N", "B", 13)
    pdf.set_text_color(*color)
    pdf.multi_cell(0, 8, text, align="L")
    pdf.set_draw_color(*color)
    pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
    pdf.ln(2)


def _p(pdf: _Note, text: str, size: float = 10, bold: bool = False, color=(22, 35, 28), indent: float = 0) -> None:
    if not text:
        return
    pdf.set_font("N", "B" if bold else "", size)
    pdf.set_text_color(*color)
    pdf.set_x(pdf.l_margin + indent)
    pdf.multi_cell(pdf.w - pdf.l_margin - pdf.r_margin - indent, size * 0.62, text, align="L")
    pdf.ln(1)


def _box(pdf: _Note, label: str, text: str) -> None:
    """라벨 + 연한 바탕 상자"""
    if not text:
        return
    pdf.set_font("N", "B", 9)
    pdf.set_text_color(*GRAY)
    pdf.set_x(pdf.l_margin + 4)
    pdf.cell(0, 6, label)
    pdf.ln(6)
    pdf.set_fill_color(*SOFT)
    pdf.set_font("N", "", 10)
    pdf.set_text_color(22, 35, 28)
    pdf.set_x(pdf.l_margin + 4)
    pdf.multi_cell(pdf.w - pdf.l_margin - pdf.r_margin - 4, 6.2, text, fill=True, padding=2, align="L")
    pdf.ln(2)


def build(week: int, concept_ids: list[str], graded: dict, note: dict, confusions: dict, memo: str) -> bytes:
    cmap = data.concept_by_id()
    rows = {r["q"]["id"]: r for r in graded["rows"]}
    pdf = new_pdf()
    pdf.add_page()

    pdf.set_font("N", "B", 20)
    pdf.set_text_color(*GREEN)
    pdf.cell(0, 11, f"{week}주차 오답·정리 노트")
    pdf.ln(12)
    _p(pdf, f"{date.today():%Y. %m. %d.} · 범위: {', '.join(cmap[c]['name'] for c in concept_ids)}", 9, color=GRAY)
    _p(pdf, f"점수 {graded['score']} / {graded['total']}  ·  {note['headline']}", 11, bold=True)

    if note.get("weaknesses"):
        _h(pdf, "① 약점 개념")
        for x in note["weaknesses"]:
            _p(pdf, f"• {cmap[x['concept_id']]['name']}", 10.5, bold=True)
            _p(pdf, x["diagnosis"], 10, indent=4)

    wrong = [r for r in graded["rows"] if not r["correct"]]
    if wrong:
        _h(pdf, "② 오답 노트", RED)
        notes = {n["qid"]: n for n in note.get("wrong_notes", [])}
        for r in wrong:
            q, n = r["q"], notes.get(r["q"]["id"], {})
            _p(pdf, f"Q{r['no']}. {q['stem']}", 10.5, bold=True)
            mine = q["options"][r["chosen"]] if r["chosen"] is not None else "(안 고름)"
            _p(pdf, f"내 답: {mine}   →   정답: {q['options'][q['answer']]}", 9.5, color=GRAY, indent=4)
            _p(pdf, f"왜 그 답을 골랐을까: {n.get('why_wrong', '')}", 10, indent=4)
            _p(pdf, f"기억할 한 줄: {n.get('key_point') or q['explain']}", 10, bold=True, indent=4)
            pdf.ln(1)

    if note.get("confusion_notes"):
        _h(pdf, "③ 헷갈림 노트")
        for c in note["confusion_notes"]:
            if c["about"] == "memo":
                _p(pdf, f"내 메모: {memo.strip()}", 10.5, bold=True)
            else:
                r = rows.get(c["about"])
                if not r:
                    continue
                mark = "맞혔지만 헷갈림" if r["correct"] else "틀렸고 헷갈림"
                _p(pdf, f"Q{r['no']}. {r['q']['stem']}  ({mark})", 10.5, bold=True)
                m = confusions.get(c["about"], {}).get("note")
                if m:
                    _p(pdf, f"내가 적은 것: {m}", 9.5, color=GRAY, indent=4)
            _box(pdf, "개념 설명", c.get("explain") or c.get("answer", ""))
            _box(pdf, "이런 상황이에요", c.get("example", ""))
            _box(pdf, "한 줄 정리", c.get("summary", ""))

    if note.get("summary_notes"):
        _h(pdf, "④ 개념 정리")
        for s in note["summary_notes"]:
            _p(pdf, cmap[s["concept_id"]]["name"], 10.5, bold=True)
            for pt in s["points"]:
                _p(pdf, f"• {pt}", 10, indent=4)
    return bytes(pdf.output())
