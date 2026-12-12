"""Tutor · 개인 튜터: 답 대신 질문으로, 학생이 스스로 이해의 빈틈을 찾게 한다.

흐름
1) 학생이 직접 질문을 가져온다 → 개념 목록 중 어디에 해당하는지 찾는다(키워드 → 안 되면 AI).
2) 첫 질문은 '오개념 지도'의 고정 예측 질문 → 시작이 항상 안정적이다.
3) 이후 매 라운드: AI가 (a) 방금 답을 체크포인트 기준으로 판정하고 (b) 인정 한 문장 + 다음 질문을 만든다.
   - 학생이 대본 선택지를 골랐으면 판정은 대본(정해진 정답)을 우선한다 → 진단이 들쭉날쭉하지 않다.
   - 정답 유출 방지: AI 응답에 정답 문구가 들어가면 1회 재생성 → 또 들어가면 대본 질문으로 대체.
   - AI가 실패하면 대본(script)으로 이어 간다.
4) 최대 라운드(3)에 닿거나 '정답 보고 끝내기'를 누르면 진단 결과를 코드가 만든다(추가 AI 호출 없음).
"""
from __future__ import annotations

import json

from core import data, llm

STATUS_LABEL = {
    "understood": "✅ 이해함",
    "partial": "🟡 거의 이해함",
    "misconception": "⚠️ 헷갈림",
    "corrected": "🔄 처음엔 헷갈렸지만 스스로 고침",
    "unknown": "❔ 아직 확인 못 함",
}

SYSTEM = """너는 대학생용 AI 학습 서비스 '네잎클로버'의 소크라테스식 튜터야.
학생은 '{topic}'을 공부 중이고, 직접 궁금한 질문을 가져왔어.
목표: 정답을 알려주는 대신, 질문으로 학생이 스스로 이해의 빈틈을 찾게 하는 것.

규칙
1. 결론(정답)을 먼저 말하지 않는다. 특히 answer_phrases에 있는 표현은 절대 쓰지 않는다.
2. ack: 학생 답에서 맞는 추론이 있으면 먼저 한 문장으로 인정한다. 틀렸어도 왜 그렇게 생각했는지는 존중한다.
3. question: 다음 질문은 한 번에 하나. 학생이 틀렸으면 misconceptions의 probe처럼 반례나 구체적인 숫자 예시로 묻는다.
4. 한 개념을 최소 3번 묻는다. 학생이 맞히면 같은 개념을 숫자·조건을 바꾸거나 반대 상황·예외·실제 뉴스 장면으로
   한 단계 더 어렵게 묻는다. 틀리면 더 쉬운 예나 반례로 다시 묻는다. 아직 확인되지 않은 checkpoint가 있으면 그것부터.
   next_round가 max_rounds이고 twist가 있으면 twist 질문을 한다.
5. options: 2~4개, 짧게. 학생은 고르거나 직접 답할 수 있다.
6. assessment: 방금 학생 답을 checkpoints 중 하나 기준으로 판정한다.
   status는 understood / partial / misconception / unknown 중 하나. misconception이면 misconception_id를 쓴다.
   evidence는 학생 답에서 판정의 근거가 된 표현을 그대로 옮긴다(없으면 빈 문자열).
7. is_last가 true일 때만 done=true로 하고 question은 빈 문자열, options는 빈 배열로 둔다. 그 전에는 done=false.
8. 친근한 존댓말. ack와 question은 각각 2문장 이내. 전문 용어는 처음 한 번만 짧게 풀어 쓴다.
출력은 지정한 JSON만."""

SCHEMA = {
    "type": "object",
    "properties": {
        "assessment": {
            "type": "object",
            "properties": {
                "checkpoint_id": {"type": "string"},
                "status": {"type": "string", "enum": ["understood", "partial", "misconception", "unknown"]},
                "misconception_id": {"type": "string"},
                "evidence": {"type": "string"},
            },
            "required": ["checkpoint_id", "status"],
        },
        "ack": {"type": "string"},
        "question": {"type": "string"},
        "options": {"type": "array", "items": {"type": "string"}},
        "done": {"type": "boolean"},
    },
    "required": ["assessment", "ack", "question", "options", "done"],
}

CLASSIFY_SYSTEM = """학생의 질문이 아래 개념 목록 중 어느 개념을 가장 직접적으로 묻는지 고른다.
어느 것과도 관련이 없으면 concept_id를 "none"으로 한다. 출력은 JSON만."""
CLASSIFY_SCHEMA = {"type": "object", "properties": {"concept_id": {"type": "string"}}, "required": ["concept_id"]}


def maps() -> dict:
    return data.tutor_maps()


def max_rounds() -> int:
    return maps()["max_rounds"]


def cmap(cid: str) -> dict:
    return maps()["concepts"][cid]


# ---------------------------------------------------------------- 추천 질문 · 개념 찾기

def suggested_questions(curriculum: dict | None, limit: int = 4) -> list[tuple[str, str]]:
    """(질문, 개념ID) 목록. 커리큘럼이 있으면 그 순서를, 없으면 대표 개념(C05)부터."""
    if curriculum:
        order = [c for w in curriculum["plan"]["weeks"] for c in w.get("concept_ids", [])]
    else:
        order = ["C05", "C01", "C06", "C02"]
    out, seen = [], set()
    for cid in order:
        if cid in seen or cid not in maps()["concepts"]:
            continue
        seen.add(cid)
        out.append((cmap(cid)["suggested_questions"][0], cid))
        if len(out) >= limit:
            break
    return out


def match_concept(question: str) -> tuple[str | None, str]:
    """반환: (개념ID 또는 None, 'suggested'|'keyword'|'ai'|'none')"""
    q = question.strip()
    for cid, c in maps()["concepts"].items():
        if q in c["suggested_questions"]:
            return cid, "suggested"
    scores = {}
    for c in data.concepts():
        s = sum(len(k) for k in c.get("keywords", []) if k in q)
        if s:
            scores[c["id"]] = s
    if scores:
        best = max(scores.values())
        top = [cid for cid, s in scores.items() if s == best]
        if len(top) == 1:
            return top[0], "keyword"
    try:
        out = llm.generate_json(
            call_id="tutor.classify",
            system=CLASSIFY_SYSTEM,
            prompt=json.dumps({"question": q, "concepts": [{k: c[k] for k in ("id", "name", "summary")}
                                                           for c in data.concepts()]}, ensure_ascii=False),
            schema=CLASSIFY_SCHEMA,
            temperature=0.0,
            fast=True,
        )
        cid = out.get("concept_id")
        if cid in maps()["concepts"]:
            return cid, "ai"
    except Exception:
        pass
    if scores:  # 동점이면 번호가 앞선(선수) 개념
        return sorted(top, key=lambda x: int(x[1:]))[0], "keyword"
    return None, "none"


# ---------------------------------------------------------------- 세션

def start(cid: str, user_question: str) -> dict:
    m = cmap(cid)
    start_id = m["script"]["start"]
    node = m["script"]["nodes"][start_id]
    return {
        "cid": cid,
        "user_question": user_question,
        "node": start_id,             # 지금 질문이 대본에서 왔으면 노드 ID, AI가 만들었으면 None
        "current": {"ack": "", "question": node["question"], "options": [o["label"] for o in node["options"]],
                    "source": "script"},
        "turns": [],                  # [{ack, question, choice, reason, source}]
        "assess": {},                 # checkpoint_id -> {status, misconception_id, evidence}
        "hints_used": 0,
        "done": False,
        "ended_by": None,             # 'rounds' | 'ai' | 'give_up' | 'script_end'
        "notices": [],
    }


def _leaks(text: str, phrases: list[str]) -> bool:
    t = (text or "").replace(" ", "")
    return any(p.replace(" ", "") in t for p in phrases)


def _script_option(m: dict, node_id: str | None, choice: str | None) -> dict | None:
    if not node_id or not choice:
        return None
    node = m["script"]["nodes"][node_id]
    return next((o for o in node["options"] if o["label"] == choice), None)


def _record(sess: dict, checkpoint: str, status: str, mis: str | None, evidence: str) -> None:
    prev = sess["assess"].get(checkpoint)
    if prev and status == "understood" and prev["status"] in ("misconception", "partial", "corrected"):
        # 처음엔 틀렸다가 문답 중에 스스로 고친 경우: 이 순간이 튜터 방식의 핵심 가치라 따로 남긴다
        sess["assess"][checkpoint] = {**prev, "status": "corrected", "after": evidence}
        return
    sess["assess"][checkpoint] = {"status": status, "misconception_id": mis, "evidence": evidence}


def _ai_turn(sess: dict, m: dict, is_last: bool, extra_note: str = "") -> dict:
    topic = data.topic()["title"]
    concept = data.concept_by_id()[sess["cid"]]
    payload = {
        "concept": {"name": concept["name"], "key_idea": m["key_idea"], "checkpoints": m["checkpoints"],
                    "misconceptions": m["misconceptions"], "twist": m.get("twist")},
        "answer_phrases": m["answer_phrases"],
        "student_question": sess["user_question"],
        "dialog": [{"tutor": t["question"], "student_choice": t["choice"], "student_reason": t["reason"]}
                   for t in sess["turns"]],
        "already_checked": {k: v["status"] for k, v in sess["assess"].items()},
        "next_round": len(sess["turns"]) + 1,
        "max_rounds": max_rounds(),
        "is_last": is_last,
    }
    prompt = json.dumps(payload, ensure_ascii=False) + (("\n\n" + extra_note) if extra_note else "")
    return llm.generate_json(
        call_id=f"tutor.{sess['cid']}.{len(sess['turns'])}" + (".retry" if extra_note else ""),
        system=SYSTEM.format(topic=topic),
        prompt=prompt,
        schema=SCHEMA,
        temperature=0.6,
        fast=True,
    )


def _next_script_node(m: dict, sess: dict, picked: dict | None) -> str | None:
    if picked and picked.get("next"):
        return picked["next"]
    # 대본 밖 질문이었으면, 아직 확인 안 한 체크포인트를 다루는 노드로
    for nid, node in m["script"]["nodes"].items():
        if node["checkpoint"] not in sess["assess"] and nid != sess.get("node"):
            return nid
    return None


def answer(sess: dict, choice: str | None, reason: str) -> dict:
    """학생 답을 반영하고 다음 질문(또는 종료)을 정한다. sess를 바꿔서 돌려준다."""
    m = cmap(sess["cid"])
    cur = sess["current"]
    sess["turns"].append({**cur, "choice": choice or "", "reason": reason.strip()})
    rounds = len(sess["turns"])
    is_last = rounds >= max_rounds()
    picked = _script_option(m, sess["node"], choice)
    evidence = reason.strip() or (choice or "")

    # 1) 대본 선택지를 골랐으면 판정은 대본이 정한다
    if picked:
        node = m["script"]["nodes"][sess["node"]]
        _record(sess, node["checkpoint"], "understood" if picked["ok"] else "misconception",
                picked["misconception"], evidence)

    # 2) AI로 인정 + 다음 질문 (+ 대본 밖 답이면 판정까지)
    out = None
    try:
        out = _ai_turn(sess, m, is_last)
        if not is_last and _leaks(out.get("ack", "") + out.get("question", ""), m["answer_phrases"]):
            out = _ai_turn(sess, m, is_last, extra_note="직전 응답에 정답 표현이 들어갔어요. 결론을 말하지 말고 질문으로만 이끌어 주세요.")
            if _leaks(out.get("ack", "") + out.get("question", ""), m["answer_phrases"]):
                sess["notices"].append("AI 응답이 정답을 먼저 말해서, 준비된 질문으로 바꿨어요.")
                out = None
    except llm.LLMError:
        out = None
    except Exception as e:
        sess["notices"].append(f"AI 응답 형식 오류: {e}")
        out = None

    if out is not None and not picked:
        a = out.get("assessment") or {}
        cps = {c["id"] for c in m["checkpoints"]}
        if a.get("checkpoint_id") in cps and a.get("status") in STATUS_LABEL:
            _record(sess, a["checkpoint_id"], a["status"], a.get("misconception_id"),
                    a.get("evidence") or evidence)

    # 3) 끝낼지 결정 (코드가 최종 판정)
    if is_last:   # 맞혀도 바로 끝내지 않고, 최대 라운드(3번)까지 더 어려운 상황으로 묻는다
        sess["done"] = True
        sess["ended_by"] = "rounds" if is_last else "ai"
        sess["final_ack"] = (out or {}).get("ack") or (picked or {}).get("ack", "")
        return sess

    if out is not None and out.get("question") and len(out.get("options") or []) >= 2:
        sess["node"] = None
        sess["current"] = {"ack": out.get("ack", ""), "question": out["question"],
                           "options": out["options"][:4], "source": "ai"}
        return sess

    # 4) 대본으로 이어 가기
    nxt = _next_script_node(m, sess, picked)
    if nxt is None:
        sess["done"] = True
        sess["ended_by"] = "script_end"
        sess["final_ack"] = (picked or {}).get("ack", "")
        return sess
    node = m["script"]["nodes"][nxt]
    sess["node"] = nxt
    sess["current"] = {"ack": (picked or {}).get("ack", ""), "question": node["question"],
                       "options": [o["label"] for o in node["options"]], "source": "script"}
    return sess


def give_up(sess: dict) -> dict:
    sess["done"] = True
    sess["ended_by"] = "give_up"
    sess["final_ack"] = ""
    return sess


def next_hint(sess: dict) -> str | None:
    hints = cmap(sess["cid"])["hints"]
    if sess["hints_used"] >= len(hints):
        return None
    h = hints[sess["hints_used"]]
    sess["hints_used"] += 1
    return h


# ---------------------------------------------------------------- 결과

def result(sess: dict) -> dict:
    m = cmap(sess["cid"])
    mis_by_id = {x["id"]: x for x in m["misconceptions"]}
    rows, confused, corrected = [], [], []
    for cp in m["checkpoints"]:
        a = sess["assess"].get(cp["id"])
        status = a["status"] if a else "unknown"
        rows.append({"label": cp["label"], "status": status, "status_label": STATUS_LABEL[status]})
        if a and status in ("misconception", "partial", "corrected"):
            belief = mis_by_id.get(a.get("misconception_id") or "", {}).get("belief")
            item = {"checkpoint": cp["label"], "belief": belief, "evidence": a.get("evidence", ""),
                    "after": a.get("after", "")}
            (corrected if status == "corrected" else confused).append(item)
    concept = data.concept_by_id()[sess["cid"]]
    res = [r for r in data.resources() if sess["cid"] in r["concepts"]]
    res.sort(key=lambda r: (len(r["concepts"]), r["minutes"]))
    return {
        "concept": concept,
        "rows": rows,
        "confused": confused,
        "corrected": corrected,
        "summary": m["summary"],
        "resource": res[0] if res else None,
        "statuses": {cp["id"]: (sess["assess"].get(cp["id"]) or {}).get("status", "unknown") for cp in m["checkpoints"]},
    }


def takehome_prompt(sess: dict) -> str:
    return takehome_text(data.concept_by_id()[sess["cid"]]["name"], sess["user_question"])


def takehome_text(concept_name: str, question: str) -> str:
    return f"""너는 소크라테스식 튜터야. 나는 '{concept_name}'을(를) 공부하고 있어.
내 질문: "{question}"

[규칙]
- 정답을 먼저 말하지 마. 내가 스스로 답을 찾도록 질문으로 이끌어 줘.
- 한 번에 질문 하나만 해. 고를 수 있는 선택지 2~4개도 같이 줘.
- 내 답에서 맞는 추론은 먼저 한 문장으로 인정해 줘.
- 내가 틀리면 반례나 구체적인 숫자 예시로 다시 물어봐.
- 문답은 3번까지만. 끝나면 '내가 이해한 것 / 헷갈린 것 / 다음에 할 일'을 정리해 줘.
- 내가 "정답 알려줘"라고 하면 그때 짧게 정리해 줘."""
