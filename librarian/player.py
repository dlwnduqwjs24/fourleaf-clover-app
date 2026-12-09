"""청취자 질문 팝업이 있는 팟캐스트 플레이어 (st.components.v2, 빌드 없이 HTML/CSS/JS만).

- 재생 중 '청취자 질문' 시각에 도달하면 잠깐 멈추고 팝업으로 객관식을 띄운다.
- 답을 고르면 해설 → '진행자 답 듣기'로 이어 듣기. '건너뛰고 이어 듣기'도 가능.
- 앞으로 크게 건너뛴(탐색한) 구간의 질문은 띄우지 않는다. 대신 '질문 지점으로' 버튼으로 바로 갈 수 있다.
- 고른 답은 Python으로 돌려보낸다(answers). 재실행돼도 플레이어를 다시 만들지 않아 재생이 끊기지 않는다.
"""
from __future__ import annotations

import streamlit as st

CSS = """
:host, .pc { font-family: inherit; color: #111827; }
.pc { border: 1px solid #E5E7EB; border-radius: 16px; padding: 18px 20px; background: #fff; }
.pc .head { display: flex; align-items: center; gap: 10px; margin-bottom: 12px; font-weight: 700; }
.pc .head .ico { width: 34px; height: 34px; border-radius: 10px; background: #7C3AED1A;
  display: flex; align-items: center; justify-content: center; }
.pc .head .sub { font-weight: 400; color: #6B7280; font-size: 0.85rem; }
.pc audio { width: 100%; }
.pc .jumps { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; align-items: center; }
.pc .jumps .lbl { color: #6B7280; font-size: 0.82rem; margin-right: 4px; }
.pc .jumps button { border: 1px solid #E5E7EB; background: #F7FAF8; border-radius: 999px; padding: 4px 12px;
  font: inherit; font-size: 0.82rem; cursor: pointer; }
.pc .jumps button:hover { border-color: #7C3AED; color: #7C3AED; }
.pc .jumps button.done::after { content: " ✓"; color: #059669; }
.backdrop { position: fixed; inset: 0; background: rgba(17,24,39,0.45); display: flex; align-items: center;
  justify-content: center; z-index: 999999; padding: 16px; }
.hidden { display: none !important; }
.card { background: #fff; border-radius: 18px; max-width: 560px; width: 100%; padding: 24px 26px;
  box-shadow: 0 20px 60px rgba(0,0,0,0.25); animation: pop .18s ease-out; font-family: inherit; }
@keyframes pop { from { transform: scale(.96); opacity: 0 } to { transform: scale(1); opacity: 1 } }
.card .eyebrow { color: #7C3AED; font-weight: 700; font-size: 0.85rem; }
.card .listener { font-size: 1.15rem; font-weight: 800; margin: 8px 0 14px; line-height: 1.45; }
.card .q { color: #374151; margin-bottom: 10px; font-size: 0.95rem; }
.card .opts { display: flex; flex-direction: column; gap: 8px; }
.card .opts button { text-align: left; border: 1.5px solid #E5E7EB; background: #fff; border-radius: 12px;
  padding: 10px 14px; font: inherit; font-size: 0.95rem; cursor: pointer; line-height: 1.4; }
.card .opts button:hover:not(:disabled) { border-color: #7C3AED; background: #7C3AED0D; }
.card .opts button:disabled { cursor: default; color: #9CA3AF; opacity: 1; }
.card .opts button.correct:disabled, .card .opts button.wrong:disabled { color: #111827; }
.card .opts button.correct { border-color: #059669; background: #ECFDF5; }
.card .opts button.wrong { border-color: #DC2626; background: #FEF2F2; }
.card .fb { margin-top: 12px; padding: 12px 14px; border-radius: 12px; background: #F7FAF8; font-size: 0.93rem;
  line-height: 1.5; }
.card .actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 14px; }
.card .actions button { font: inherit; border-radius: 10px; padding: 8px 14px; cursor: pointer; font-size: 0.9rem; }
.card .skip { border: 1px solid #E5E7EB; background: #fff; color: #6B7280; }
.card .resume { border: none; background: #7C3AED; color: #fff; font-weight: 700; }
"""

JS = r"""
export default function (component) {
  const { data, setStateValue, parentElement } = component;
  let root = parentElement.querySelector('.pc');
  if (!root) {
    root = document.createElement('div');
    root.className = 'pc';
    root.innerHTML = `
      <div class="head"><div class="ico">🎧</div><div><div class="ttl"></div><div class="sub"></div></div></div>
      <audio controls preload="metadata"></audio>
      <div class="jumps"></div>
      <div class="backdrop hidden"><div class="card" role="dialog" aria-modal="true">
        <div class="eyebrow">🙋 청취자 질문이 들어왔어요 · 잠깐 멈췄어요</div>
        <div class="listener"></div><div class="q"></div><div class="opts"></div>
        <div class="fb hidden"></div>
        <div class="actions"><button class="skip">건너뛰고 이어 듣기</button>
          <button class="resume hidden">▶ 진행자 답 듣기</button></div>
      </div></div>`;
    parentElement.appendChild(root);

    const s = { handled: {}, answers: Object.assign({}, data.answers || {}), last: 0, cur: null,
                started: false, popups: true, cues: data.cues || [] };
    for (const k in s.answers) s.handled[k] = true;
    root.__s = s;

    const $ = (q) => root.querySelector(q);
    const audio = $('audio'), back = $('.backdrop'), opts = $('.opts'), fb = $('.fb');
    const skipBtn = $('.skip'), resumeBtn = $('.resume');
    audio.src = data.src;
    $('.ttl').textContent = data.title || '';
    $('.sub').textContent = data.subtitle || '';

    const fmt = (t) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;
    const send = () => setStateValue('answers', Object.assign({}, s.answers));

    const jumps = $('.jumps');
    if (s.cues.length) {
      const lbl = document.createElement('span'); lbl.className = 'lbl'; lbl.textContent = '질문 지점으로 바로 가기';
      jumps.appendChild(lbl);
    }
    s.cues.forEach((c, i) => {
      const b = document.createElement('button');
      b.textContent = `Q${i + 1} · ${fmt(c.t)}`;
      b.dataset.id = c.id;
      if (s.handled[c.id]) b.classList.add('done');
      b.onclick = () => {
        delete s.handled[c.id];               // 일부러 찾아간 질문은 다시 띄운다
        audio.currentTime = Math.max(0, c.t - 8);
        s.last = audio.currentTime;
        audio.play();
      };
      jumps.appendChild(b);
    });
    const markDone = (id) => { const b = jumps.querySelector(`button[data-id="${id}"]`); if (b) b.classList.add('done'); };

    const close = () => { back.classList.add('hidden'); s.cur = null; };
    const show = (c) => {
      s.cur = c;
      audio.pause();
      $('.listener').textContent = `“${c.listener}”`;
      $('.q').textContent = c.question;
      opts.innerHTML = '';
      c.options.forEach((o, i) => {
        const b = document.createElement('button');
        b.textContent = `${i + 1}. ${o}`;
        b.onclick = () => choose(c, i);
        opts.appendChild(b);
      });
      fb.classList.add('hidden');
      skipBtn.classList.remove('hidden');
      resumeBtn.classList.add('hidden');
      back.classList.remove('hidden');
    };
    const choose = (c, i) => {
      const ok = i === c.answer;
      [...opts.children].forEach((b, j) => {
        b.disabled = true;
        if (j === c.answer) b.classList.add('correct');
        else if (j === i) b.classList.add('wrong');
      });
      fb.textContent = (ok ? '✅ 맞혔어요! ' : `🤔 아쉬워요. 정답은 ${c.answer + 1}번이에요. `) + c.explain
        + ' 이제 진행자의 실제 답을 들어 보세요.';
      fb.classList.remove('hidden');
      skipBtn.classList.add('hidden');
      resumeBtn.classList.remove('hidden');
      s.answers[c.id] = { choice: i, correct: ok };
      s.handled[c.id] = true;
      markDone(c.id);
      send();
    };
    skipBtn.onclick = () => {
      const c = s.cur; if (!c) return;
      if (!(c.id in s.answers)) { s.answers[c.id] = { skipped: true }; send(); }
      s.handled[c.id] = true;
      markDone(c.id);
      close(); audio.play();
    };
    resumeBtn.onclick = () => { close(); audio.play(); };

    audio.addEventListener('play', () => {
      if (!s.started) { s.started = true; setStateValue('started', true); }
    });
    audio.addEventListener('seeked', () => { s.last = audio.currentTime; });
    audio.addEventListener('timeupdate', () => {
      const cur = audio.currentTime, prev = s.last;
      s.last = cur;
      if (!s.popups || s.cur || audio.seeking || audio.paused) return;
      if (cur < prev || cur - prev > 1.5) return;   // 탐색으로 건너뛴 구간은 무시
      for (const c of s.cues) {
        if (!s.handled[c.id] && c.t > prev && c.t <= cur + 0.05) { show(c); break; }
      }
    });
  }
  root.__s.popups = data.popups !== false;
}
"""

_player = st.components.v2.component("clover_podcast_player", css=CSS, js=JS)


def podcast_player(*, key: str, src: str, title: str, subtitle: str, cues: list[dict],
                   popups: bool, answers: dict | None) -> dict:
    """반환: {"answers": {qid: {"choice": i, "correct": bool} | {"skipped": True}}, "started": bool}"""
    payload = {
        "src": src, "title": title, "subtitle": subtitle, "popups": popups,
        "answers": answers or {},
        "cues": [{k: q[k] for k in ("id", "t", "listener", "question", "options", "answer", "explain")}
                 for q in cues],
    }
    r = _player(key=key, data=payload, on_answers_change=lambda: None, on_started_change=lambda: None)
    return {"answers": getattr(r, "answers", None) or {}, "started": bool(getattr(r, "started", False))}
