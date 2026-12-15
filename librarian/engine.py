"""Librarian(자료 큐레이터): 팀이 static/librarian/<묶음>/ 폴더에 올린 학습물을 읽어 체험으로 만든다.

묶음 하나 = Gemini Notebook(구 NotebookLM)의 노트북 하나.
같은 소스로 만든 학습물(팟캐스트·도미노 맵·인포그래픽)이 한 폴더에 모인다.
파일 이름만 정해진 대로 넣으면 앱이 알아서 찾는다 → 폴더 안 README.md 참고.

이 모듈은 Streamlit에 의존하지 않는다(테스트하기 쉽게).
"""
from __future__ import annotations

import csv
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "static" / "librarian"
URL_BASE = "app/static/librarian"   # server.enableStaticServing = true 일 때 static/ 폴더가 이 주소로 열린다

AUDIO_EXTS = ("mp3", "m4a", "wav", "ogg")
IMAGE_EXTS = ("png", "jpg", "jpeg", "webp")
VIDEO_EXTS = ("mp4", "webm")

DOMINO_COLS = ["사슬", "순서", "도미노", "왜 이어지나", "헷갈리는 보기1", "헷갈리는 보기2", "개념", "자료 위치"]

MATERIALS = [  # (key, 아이콘(구글 Material), 이름, 어떤 감각)
    ("podcast", ":material/headphones:", "팟캐스트", "듣다가 질문이 끼어들어요"),
    ("mindmap", ":material/account_tree:", "마인드맵", "개념 사이 관계를 한눈에 봐요"),
    ("infographic", ":material/image:", "인포그래픽", "한 장으로 전체를 봐요"),
]   # 12/15: 도미노 맵은 Librarian 화면에서 뺌(주엽). 불러오는 코드는 빠른 코스가 아직 써서 남겨 둠


# ------------------------------------------------------------------ 시간

def parse_time(v) -> float | None:
    """'3:12', '03:12', '1:02:03', '192', 192 → 초. 비어 있거나 이상하면 None."""
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v) if v >= 0 else None
    s = str(v).strip()
    if not s:
        return None
    if re.fullmatch(r"\d+(\.\d+)?", s):
        return float(s)
    parts = s.split(":")
    if not all(re.fullmatch(r"\d+(\.\d+)?", p) for p in parts) or len(parts) > 3:
        return None
    sec = 0.0
    for p in parts:
        sec = sec * 60 + float(p)
    return sec


def fmt_time(sec: float) -> str:
    sec = int(sec)
    return f"{sec // 60}:{sec % 60:02d}"


# ------------------------------------------------------------------ 파일 찾기

def _find(folder: Path, stem: str, exts: tuple[str, ...]) -> Path | None:
    for ext in exts:
        for cand in (folder / f"{stem}.{ext}", folder / f"{stem}.{ext.upper()}"):
            if cand.is_file():
                return cand
    return None


def signature() -> tuple:
    """폴더 안 파일들의 (경로, 수정 시각, 크기). 캐시 무효화용."""
    if not BASE.is_dir():
        return ()
    return tuple(sorted((str(p.relative_to(BASE)), p.stat().st_mtime, p.stat().st_size)
                        for p in BASE.rglob("*") if p.is_file()))


# ------------------------------------------------------------------ 팟캐스트 팝업 질문

def load_cues(path: Path | None) -> dict:
    """{"questions": [...시각 있는 것, 시간순], "planned": [...전체], "missing_time": n, "errors": [...]}"""
    out = {"questions": [], "planned": [], "missing_time": 0, "errors": []}
    if path is None or not path.is_file():
        return out
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        out["errors"].append(f"podcast_cues.json을 읽지 못했어요: {e}")
        return out
    for i, q in enumerate(raw.get("questions", []), 1):
        qid = str(q.get("id") or f"q{i}")
        opts = [str(o) for o in (q.get("options") or []) if str(o).strip()]
        ans = q.get("answer")
        if not q.get("listener") or len(opts) < 2 or not isinstance(ans, int) or not 0 <= ans < len(opts):
            out["errors"].append(f"{qid}: listener·options(2개 이상)·answer(0부터 시작하는 번호)를 확인해 주세요")
            continue
        item = {
            "id": qid,
            "t": parse_time(q.get("at")),
            "concept": q.get("concept") or "",
            "listener": str(q["listener"]),
            "question": str(q.get("question") or "진행자는 뭐라고 답할까요?"),
            "options": opts,
            "answer": ans,
            "explain": str(q.get("explain") or ""),
        }
        out["planned"].append(item)
        if item["t"] is None:
            out["missing_time"] += 1
        else:
            out["questions"].append(item)
    out["questions"].sort(key=lambda x: x["t"])
    return out


# ------------------------------------------------------------------ 도미노 맵

def load_domino(path: Path | None) -> dict:
    """CSV → {"chains": [{"name", "steps": [{"text","why","distractors","concept","where"}]}], "errors": [...]}"""
    out: dict = {"chains": [], "errors": []}
    if path is None or not path.is_file():
        return out
    try:
        with path.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
    except Exception as e:  # noqa: BLE001
        out["errors"].append(f"{path.name}을(를) 읽지 못했어요: {e}")
        return out
    if rows and not {"사슬", "도미노"} <= set(rows[0].keys()):
        out["errors"].append(f"{path.name}의 첫 줄(열 이름)이 달라요. 필요한 열: {', '.join(DOMINO_COLS)}")
        return out
    chains: dict[str, list] = {}
    for n, r in enumerate(rows, 2):
        name = (r.get("사슬") or "").strip()
        text = (r.get("도미노") or "").strip()
        if not name or not text:
            continue
        try:
            order = float((r.get("순서") or "").strip() or n)
        except ValueError:
            out["errors"].append(f"{n}번째 줄: '순서'가 숫자가 아니에요")
            order = float(n)
        chains.setdefault(name, []).append((order, {
            "text": text,
            "why": (r.get("왜 이어지나") or "").strip(),
            "distractors": [d.strip() for d in (r.get("헷갈리는 보기1"), r.get("헷갈리는 보기2")) if d and d.strip()],
            "concept": (r.get("개념") or "").strip().upper(),
            "where": (r.get("자료 위치") or "").strip(),
        }))
    for name, items in chains.items():
        steps = [s for _, s in sorted(items, key=lambda x: x[0])]
        if len(steps) < 2:
            out["errors"].append(f"'{name}' 사슬은 도미노가 2개 이상이어야 해요")
            continue
        for i, s in enumerate(steps[1:], 2):
            if not s["why"]:
                out["errors"].append(f"'{name}' {i}번 도미노에 '왜 이어지나'가 비어 있어요")
        out["chains"].append({"name": name, "steps": steps})
    return out


def options_for(chain: dict, idx: int) -> list[dict]:
    """idx번째 도미노를 맞히는 보기. 정답 + 헷갈리는 보기들을 사슬·번호로 고정된 순서로 섞는다
    (다시 그려져도 보기 순서가 바뀌지 않게)."""
    step = chain["steps"][idx]
    opts = [{"text": step["text"], "correct": True}] + [{"text": d, "correct": False} for d in step["distractors"]]
    random.Random(f"{chain['name']}#{idx}").shuffle(opts)
    return opts


# ------------------------------------------------------------------ 묶음

def _read_json(path: Path) -> tuple[dict, str | None]:
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except Exception as e:  # noqa: BLE001
        return {}, f"{path.parent.name}/bundle.json을 읽지 못했어요: {e}"


def load_bundle(folder: Path) -> dict:
    meta, err = _read_json(folder / "bundle.json")
    bid = folder.name
    errors = [err] if err else []

    audio = _find(folder, "podcast", AUDIO_EXTS)
    cues = load_cues(folder / "podcast_cues.json")
    errors += cues["errors"]
    podcast = None
    if audio:
        podcast = {**(meta.get("podcast") or {}), "file": audio.name, "url": f"{URL_BASE}/{bid}/{audio.name}",
                   "path": str(audio), "mb": round(audio.stat().st_size / 1e6, 1)}

    dom_path, draft = folder / "domino.csv", False
    if not dom_path.is_file():
        dom_path, draft = folder / "domino.draft.csv", True
    dom = load_domino(dom_path if dom_path.is_file() else None)
    errors += dom["errors"]
    domino = {"chains": dom["chains"], "draft": draft, "file": dom_path.name} if dom["chains"] else None

    img = _find(folder, "infographic", IMAGE_EXTS)
    infographic = {**(meta.get("infographic") or {}), "file": img.name, "path": str(img)} if img else None
    speakers = []
    sp_file = folder / "podcast_speakers.json"
    if sp_file.is_file():   # [[시작초, 끝초, 0|1], ...] — 음원을 분석해 만든 '누가 말하는지' 구간
        try:
            speakers = json.loads(sp_file.read_text(encoding="utf-8")).get("segments", [])
        except Exception as e:  # noqa: BLE001
            errors.append(f"podcast_speakers.json 읽기 실패: {e}")
    # 팟캐스트 여러 편(12/15): 1편 = podcast.*, 2편부터 bundle.json의 more_episodes
    episodes = []
    if podcast:
        episodes.append({**podcast, "title": podcast.get("title") or meta.get("title") or bid, "speakers": speakers,
                         "ep": podcast.get("ep") or "EP. 01"})
    for i, e in enumerate(meta.get("more_episodes") or [], 2):
        f = folder / (e.get("file") or "")
        if not (e.get("file") and f.is_file()):
            errors.append(f"more_episodes {i}편 음원 파일이 없어요: {e.get('file')}")
            continue
        spk = []
        sf = folder / (e.get("speakers") or "")
        if e.get("speakers") and sf.is_file():
            try:
                spk = json.loads(sf.read_text(encoding="utf-8")).get("segments", [])
            except Exception as ex:  # noqa: BLE001
                errors.append(f"{e['speakers']} 읽기 실패: {ex}")
        episodes.append({**e, "url": f"{URL_BASE}/{bid}/{f.name}", "path": str(f), "mb": round(f.stat().st_size / 1e6, 1),
                         "speakers": spk, "ep": e.get("ep") or f"EP. {i:02d}"})
    mm = _find(folder, "mindmap", IMAGE_EXTS)
    mindmap = {**(meta.get("mindmap") or {}), "file": mm.name, "path": str(mm)} if mm else None

    vid_file = _find(folder, "video", VIDEO_EXTS)
    vid_url = ((meta.get("video") or {}).get("url") or "").strip()
    video = None
    if vid_file or vid_url:
        video = {**(meta.get("video") or {}), "path": str(vid_file) if vid_file else None, "url": vid_url}

    return {
        "id": bid,
        "title": meta.get("title") or bid,
        "subtitle": meta.get("subtitle") or "",
        "topic_label": meta.get("topic_label") or "",
        "order": meta.get("order", 99),
        "concepts": meta.get("concepts") or [],
        "resource_ids": meta.get("resource_ids") or [],
        "notebook_url": (meta.get("notebook_url") or "").strip(),
        "sources": [s for s in (meta.get("sources") or []) if s.get("title")],
        "podcast": podcast,
        "podcast_meta": meta.get("podcast") or {},
        "cues": cues,
        "domino": domino,
        "infographic": infographic,
        "infographic_meta": meta.get("infographic") or {},
        "mindmap": mindmap,
        "speakers": speakers,
        "episodes": episodes,
        "mindmap_meta": meta.get("mindmap") or {},
        "video": video,
        "errors": errors,
    }


def load_bundles(base: Path | None = None) -> list[dict]:
    base = base or BASE
    if not base.is_dir():
        return []
    out = [load_bundle(d) for d in base.iterdir() if d.is_dir() and (d / "bundle.json").is_file()]
    return sorted(out, key=lambda b: (b["order"], b["title"]))


def available(bundle: dict) -> list[str]:
    """이 묶음에 실제로 들어 있는 학습물 key 목록"""
    return [k for k, *_ in MATERIALS if bundle.get(k)] + (["video"] if bundle.get("video") else [])


def is_ready(bundle: dict) -> bool:
    return bool(available(bundle))


# ------------------------------------------------------------------ 결과 정리

def podcast_summary(answers: dict | None, cues: list[dict]) -> dict:
    answers = answers or {}
    by_id = {q["id"]: q for q in cues}
    right = [q for qid, a in answers.items() if (q := by_id.get(qid)) and a.get("choice") == q["answer"]]
    wrong = [q for qid, a in answers.items()
             if (q := by_id.get(qid)) and a.get("choice") is not None and a.get("choice") != q["answer"]]
    skipped = [q for qid, a in answers.items() if (q := by_id.get(qid)) and a.get("skipped")]
    return {"right": right, "wrong": wrong, "skipped": skipped, "total": len(cues)}


def domino_summary(chain: dict, results: dict) -> dict:
    """results: {도미노 번호: True(맞힘) | False(틀림) | None(바로 봄)}"""
    guessed = {i: v for i, v in results.items() if v is not None}
    wrong = [i for i, v in guessed.items() if v is False]
    return {"guessed": len(guessed), "right": sum(1 for v in guessed.values() if v),
            "wrong_steps": [chain["steps"][i] for i in sorted(wrong)], "total": len(chain["steps"]) - 1}


# ------------------------------------------------------------------ 가져가기 (Gemini Notebook 따라 하기)

def _listener_questions(questions: list[str] | None) -> str:
    qs = questions or ["[내가 헷갈리는 질문 1]", "[내가 헷갈리는 질문 2]", "[내가 헷갈리는 질문 3]"]
    return "\n".join(f"질문{i}: {q}" for i, q in enumerate(qs[:3], 1))


def audio_prompt(topic: str, questions: list[str] | None = None, level: str = "대학 신입생") -> str:
    return (f"{level}이 '{topic}'을(를) 처음 공부하는 상황이라고 생각하고 쉽게 설명해 줘. "
            f"중간에 '청취자 질문' 코너를 정확히 {min(3, len(questions or [1, 2, 3]))}번 넣고, "
            "진행자가 질문을 그대로 읽은 뒤 잠깐 멈췄다가 답해 줘.\n"
            f"{_listener_questions(questions)}\n"
            "전문 용어는 처음 나올 때 한 번만 짧게 풀어 줘.")


def domino_prompt(start_event: str) -> str:
    return f"""소스에 있는 내용만 근거로, '{start_event}'에서 시작하는 인과 사슬(도미노)을 4~5칸으로 만들어 줘.
표로 정리해 줘: 순서 | 도미노(한 문장) | 왜 이어지나 | 헷갈리는 보기 2개 | 근거(소스와 위치)
- 각 칸은 바로 앞 칸의 결과로 일어나는 일이어야 해.
- '헷갈리는 보기'는 흔한 오해를 가진 사람이 고를 법한 오답으로 만들어 줘.
- 소스에서 근거를 못 찾은 칸은 근거에 '소스에 없음'이라고 적어 줘. 지어내지 마."""


def infographic_prompt(topic: str) -> str:
    return (f"'{topic}'을(를) 대학 신입생이 한눈에 보는 한 장으로 만들어 줘. "
            "원인에서 결과로 가는 화살표 흐름을 중심으로, 예외(반대로 움직일 수 있는 경우)도 한 칸 넣어 줘. "
            "숫자는 소스에 있는 것만 써 줘.")


def takehome_items(*, topic: str | None = None, start_event: str | None = None,
                   questions: list[str] | None = None, sources: list[str] | None = None) -> list[dict]:
    """Librarian 가져가기. 값이 없으면 [ ] 자리 표시가 들어간 기본판."""
    topic = topic or "[공부할 주제]"
    start_event = start_event or "[시작 사건, 예: 기준금리 인상]"
    src_lines = "\n".join(f"- {s}" for s in sources) if sources else (
        "- 교재나 책의 PDF\n- 강의·다큐 영상의 유튜브 링크\n- 믿을 만한 기관의 해설 페이지 링크")
    return [
        {"label": "① 노트북 만들기 — 주제 하나에 노트북 하나",
         "where": "Gemini Notebook(구 NotebookLM)에서 새 노트북을 만들고 소스 추가",
         "text": f"노트북 이름: {topic}\n넣을 소스:\n{src_lines}\n"
                 "(노트북끼리는 서로의 소스를 못 봐요. 한 주제의 자료는 한 노트북에 모아 주세요.)"},
        {"label": "② 팟캐스트 — 오디오 개요 '맞춤설정'에 붙여 넣기",
         "where": "스튜디오 → 오디오 개요 → 맞춤설정(형식 Deep Dive, 언어 한국어)",
         "text": audio_prompt(topic, questions)},
        {"label": "③ 마인드맵 — 스튜디오에서 누르기만",
         "where": "스튜디오 → 마인드맵 (다 만들어지면 가지를 눌러 바로 질문)",
         "text": f"마인드맵을 만든 뒤, 헷갈리는 가지를 눌러 채팅창에 이렇게 이어 물어보세요.\n"
                 f"\"이 개념을 {topic} 소스에 나온 예시로 설명해 줘. 근거가 된 소스 위치도 알려 줘.\"\n"
                 "다 본 마인드맵은 '내려받기'로 이미지로 저장해 두면 복습할 때 한 장으로 볼 수 있어요."},
        {"label": "④ 인포그래픽 — 스튜디오 인포그래픽 설명란에 붙여 넣기",
         "where": "스튜디오 → 인포그래픽",
         "text": infographic_prompt(topic)},
        {"label": "⑤ 듣다가 질문하기 — 한국어로 쓰는 법",
         "where": "팟캐스트를 듣는 중",
         "text": "오디오 개요의 대화형 모드(진행자에게 말로 질문하기)는 지금 영어로만 돼요.\n"
                 "한국어로 들을 때는 궁금한 순간에 멈추고, 그 시각과 질문을 노트북 채팅창에 적으면\n"
                 "같은 소스를 근거로 답과 각주를 받아요. 네잎클로버의 '청취자 질문 팝업'이 이 방식을 미리 심어 둔 거예요."},
    ]
