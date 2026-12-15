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
.pc { border: 1px solid #E4E7E5; border-radius: 12px; padding: 0 0 14px; background: #fff; overflow: hidden; }
.pc > .head, .pc > audio, .pc > .jumps { margin-left: 16px; margin-right: 16px; }
.pc > audio { width: calc(100% - 32px); }
/* 비디오 팟캐스트처럼 보이는 무대 (12/14) */
.pstage { position: relative; aspect-ratio: 16 / 7.2; background: #171B20; overflow: hidden; margin-bottom: 12px; }
.pstage svg.bg { position: absolute; inset: 0; width: 100%; height: 100%; }
.pstage .neon { position: absolute; left: 50%; top: 9%; transform: translateX(-50%); font-weight: 800; letter-spacing: .18em;
  font-size: clamp(14px, 2.4vw, 22px); color: #FFE9C7; text-shadow: 0 0 6px #FFB35C, 0 0 18px #FF8A3D, 0 0 34px #FF6A2B;
  white-space: nowrap; opacity: .92; }
.pstage .onair { position: absolute; right: 3%; top: 7%; font-size: 11px; font-weight: 800; letter-spacing: .14em; color: #6B7280;
  border: 1.5px solid #3A4048; border-radius: 4px; padding: 3px 8px; background: #111418; transition: all .2s; }
.pstage.playing .onair { color: #fff; background: #D92D20; border-color: #D92D20; box-shadow: 0 0 14px rgba(217,45,32,.7); }
.pstage .ring { position: absolute; width: 11%; aspect-ratio: 1; border-radius: 50%; transform: translate(-50%, -50%) scale(1);
  border: 2px solid rgba(255,214,150,.0); transition: border-color .15s, transform .08s; pointer-events: none; }
.pstage .ring.on { border-color: rgba(255,214,150,.85); }
.pstage .r0 { left: 30.5%; top: 41%; } .pstage .r1 { left: 69.5%; top: 41%; }
.pstage .nm { position: absolute; top: 66%; font-size: 10px; font-weight: 700; color: #C9CED6; letter-spacing: .04em;
  background: rgba(0,0,0,.45); border-radius: 3px; padding: 2px 6px; transform: translateX(-50%); }
.pstage .n0 { left: 30.5%; } .pstage .n1 { left: 69.5%; }
.pstage canvas { position: absolute; left: 0; right: 0; bottom: 0; width: 100%; height: 18%; }
.pstage .lower { position: absolute; left: 3%; bottom: 22%; display: flex; flex-direction: column; gap: 1px; max-width: 62%;
  background: rgba(10,12,14,.78); border-left: 3px solid #FFB35C; padding: 7px 12px 8px; border-radius: 0 6px 6px 0; }
.pstage .lower .ep { font-size: 10px; font-weight: 800; color: #FFB35C; letter-spacing: .12em; }
.pstage .lower b { font-size: clamp(13px, 1.8vw, 17px); color: #fff; line-height: 1.3; text-shadow: 0 1px 3px rgba(0,0,0,.6); }
.pstage .lower .tm { font-size: 11px; color: #AEB4BD; font-variant-numeric: tabular-nums; }
/* 12/15 실제 사진 무대 (static/librarian/stage.jpg · Gemini로 만든 이미지) */
.pstage img.photo { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; display: none; }
.pstage .shade { position: absolute; inset: 0; display: none; pointer-events: none;
  background: linear-gradient(180deg, rgba(0,0,0,.28) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 52%, rgba(0,0,0,.72) 100%); }
.pstage.photo img.photo, .pstage.photo .shade { display: block; }
.pstage.photo svg.bg { display: none; }
.pstage.photo .neon { top: 5%; font-size: clamp(11px, 1.5vw, 14px); background: rgba(10,12,14,.55); padding: 4px 12px;
  border-radius: 999px; text-shadow: 0 0 6px #FFB35C, 0 0 14px #FF8A3D; }
.pstage.photo .ring { width: 26%; border: none; transform: translate(-50%, -50%);
  background: radial-gradient(circle, rgba(255,205,140,.30) 0%, rgba(255,205,140,.10) 38%, rgba(255,205,140,0) 64%);
  opacity: 0; transition: opacity .25s; }
.pstage.photo .ring.on { opacity: 1; }
.pstage.photo .r0 { left: 26%; top: 37%; } .pstage.photo .r1 { left: 74.5%; top: 42%; }
.pstage.photo .nm { font-size: 11px; padding: 3px 8px; background: rgba(10,12,14,.62); color: #D5DAE1; transition: all .2s; }
.pstage.photo .n0 { left: 26%; top: 54%; } .pstage.photo .n1 { left: 74.5%; top: 59%; }
.pstage .nm.on { background: #FFB35C; color: #1A1206; box-shadow: 0 0 12px rgba(255,179,92,.6); }
.pstage .credit { position: absolute; left: 2%; top: 5%; font-size: 9px; color: rgba(255,255,255,.6); display: none; }
.pstage.photo .credit { display: block; }
.pstage .big { position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%); width: 58px; height: 58px; border-radius: 50%;
  background: rgba(255,255,255,.92); border: none; cursor: pointer; display: flex; align-items: center; justify-content: center;
  box-shadow: 0 6px 20px rgba(0,0,0,.4); }
.pstage .big::after { content: ""; margin-left: 5px; border-left: 18px solid #171B20; border-top: 11px solid transparent; border-bottom: 11px solid transparent; }
.pstage.playing .big { display: none; }
.pc .head { display: flex; align-items: center; gap: 10px; margin-bottom: 8px; font-weight: 700; }
.pc .head .ttl { display: none; }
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

STAGE = r'''<div class="pstage"><svg class="bg" viewBox="0 0 800 360" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
        <defs><radialGradient id="lamp" cx="50%" cy="10%" r="70%"><stop offset="0" stop-color="#FFB35C" stop-opacity=".28"/>
          <stop offset="1" stop-color="#FFB35C" stop-opacity="0"/></radialGradient>
          <linearGradient id="desk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5A3E2B"/><stop offset="1" stop-color="#2E2017"/></linearGradient></defs>
        <rect width="800" height="360" fill="#1B2026"/>
        <g fill="#222830"><rect x="4" y="0" width="32" height="250" rx="2"/><rect x="44" y="0" width="32" height="250" rx="2"/><rect x="84" y="0" width="32" height="250" rx="2"/><rect x="124" y="0" width="32" height="250" rx="2"/><rect x="164" y="0" width="32" height="250" rx="2"/><rect x="204" y="0" width="32" height="250" rx="2"/><rect x="244" y="0" width="32" height="250" rx="2"/><rect x="284" y="0" width="32" height="250" rx="2"/><rect x="324" y="0" width="32" height="250" rx="2"/><rect x="364" y="0" width="32" height="250" rx="2"/><rect x="404" y="0" width="32" height="250" rx="2"/><rect x="444" y="0" width="32" height="250" rx="2"/><rect x="484" y="0" width="32" height="250" rx="2"/><rect x="524" y="0" width="32" height="250" rx="2"/><rect x="564" y="0" width="32" height="250" rx="2"/><rect x="604" y="0" width="32" height="250" rx="2"/><rect x="644" y="0" width="32" height="250" rx="2"/><rect x="684" y="0" width="32" height="250" rx="2"/><rect x="724" y="0" width="32" height="250" rx="2"/><rect x="764" y="0" width="32" height="250" rx="2"/></g>
        <rect width="800" height="360" fill="url(#lamp)"/>
        <rect x="560" y="60" width="150" height="96" rx="4" fill="#12161A" stroke="#2C333B"/>
        <rect x="572" y="72" width="126" height="72" fill="#101418"/>
        <g stroke="#2A3139" stroke-width="1"><line x1="572" y1="90" x2="698" y2="90"/><line x1="572" y1="108" x2="698" y2="108"/><line x1="572" y1="126" x2="698" y2="126"/></g>
        <path d="M576 134 L592 128 L604 130 L618 116 L630 118 L644 100 L656 96 L664 84" stroke="#3FBF7F" stroke-width="2.2" fill="none"/>
        <path d="M664 84 L672 104 L680 98 L692 136" stroke="#F0524A" stroke-width="2.2" fill="none"/>
        <text x="578" y="84" font-size="8" fill="#8A939D" font-family="sans-serif">빚으로 오른 주가</text>
        <rect x="652" y="138" width="42" height="10" rx="2" fill="#F0524A"/><text x="656" y="146" font-size="7" font-weight="700" fill="#fff" font-family="sans-serif">-23.4%</text>
        <rect x="70" y="80" width="80" height="110" rx="3" fill="#2A2420"/><rect x="78" y="90" width="64" height="18" fill="#7C3AED" opacity=".6"/>
        <rect x="78" y="114" width="64" height="18" fill="#0F766E" opacity=".6"/><rect x="78" y="138" width="64" height="18" fill="#B45309" opacity=".6"/>
        <g transform="translate(620 232)"><ellipse cx="0" cy="26" rx="16" ry="5" fill="#B88A2E"/><rect x="-16" y="10" width="32" height="16" fill="#D4A63A"/>
          <ellipse cx="0" cy="10" rx="16" ry="5" fill="#E8C25A"/><rect x="22" y="-2" width="44" height="28" rx="4" fill="#3A4C8F" transform="rotate(-8 44 12)"/>
          <rect x="26" y="6" width="36" height="4" fill="#1F2A55" transform="rotate(-8 44 12)"/></g>
        <g transform="translate(244,108)"><path d="M-46 150 q46 -64 92 0 z" fill="#2E5A47"/><rect x="-10" y="56" width="20" height="18" fill="#C9936F"/>
          <ellipse cx="0" cy="40" rx="26" ry="30" fill="#D7A17D"/><path d="M-27 34 q2 -34 27 -36 q27 2 27 36 q-6 -18 -27 -20 q-21 2 -27 20z" fill="#2A211C"/>
          <path d="M-30 36 a30 30 0 0 1 60 0" stroke="#111" stroke-width="5" fill="none"/><rect x="-34" y="32" width="9" height="16" rx="3" fill="#111"/><rect x="25" y="32" width="9" height="16" rx="3" fill="#111"/></g>
        <g transform="translate(556,108)"><path d="M-46 150 q46 -64 92 0 z" fill="#4A3B6B"/><rect x="-10" y="56" width="20" height="18" fill="#B98163"/>
          <ellipse cx="0" cy="40" rx="25" ry="30" fill="#C88E6B"/><path d="M-28 50 q-4 -50 28 -52 q32 2 28 52 q-4 -22 -10 -28 q-18 -10 -36 0 q-6 6 -10 28z" fill="#3B2A22"/>
          <path d="M-30 36 a30 30 0 0 1 60 0" stroke="#111" stroke-width="5" fill="none"/><rect x="-34" y="32" width="9" height="16" rx="3" fill="#111"/><rect x="25" y="32" width="9" height="16" rx="3" fill="#111"/></g>
        <g stroke="#0E1114" stroke-width="5" fill="none" stroke-linecap="round"><path d="M330 300 L344 226 L300 196"/><path d="M470 300 L456 226 L500 196"/></g>
        <g fill="#0E1114"><rect x="283" y="176" width="20" height="40" rx="9" transform="rotate(-30 293 196)"/><rect x="497" y="176" width="20" height="40" rx="9" transform="rotate(30 507 196)"/></g>
        <rect x="0" y="262" width="800" height="98" fill="url(#desk)"/><rect x="0" y="262" width="800" height="4" fill="#7A5A41"/>
        <rect x="372" y="248" width="56" height="16" rx="3" fill="#2B2F35"/><circle cx="384" cy="256" r="2.5" fill="#4ADE80"/><circle cx="394" cy="256" r="2.5" fill="#FACC15"/>
      </svg>
      <img class="photo" alt="두 진행자가 마이크 앞에서 이야기하는 팟캐스트 스튜디오"><div class="shade"></div>
      <span class="credit">이미지 · Gemini로 생성</span>
      <div class="neon">DEEP DIVE · 심층 토론</div><div class="onair">ON AIR</div>
      <span class="ring r0"></span><span class="ring r1"></span><span class="nm n0">진행자 1</span><span class="nm n1">진행자 2</span>
      <div class="lower"><span class="ep">EP. 01 · 네잎클로버 라이브러리</span><b class="lt"></b><span class="tm">0:00</span></div>
      <canvas></canvas><button class="big" aria-label="재생"></button></div>'''

JS = r"""
export default function (component) {
  const { data, setStateValue, parentElement } = component;
  let root = parentElement.querySelector('.pc');
  if (!root) {
    root = document.createElement('div');
    root.className = 'pc';
    root.innerHTML = `__STAGE__
      <div class="head"><div><div class="ttl"></div><div class="sub"></div></div></div>
      <audio controls preload="metadata"></audio>
      <div class="jumps"></div>
      <div class="backdrop hidden"><div class="card" role="dialog" aria-modal="true">
        <div class="eyebrow">청취자 질문이 들어왔어요 · 잠깐 멈췄어요</div>
        <div class="listener"></div><div class="q"></div><div class="opts"></div>
        <div class="fb hidden"></div>
        <div class="actions"><button class="skip">건너뛰고 이어 듣기</button>
          <button class="resume hidden">진행자 답 듣기</button></div>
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
    // ---- 무대: 재생 중 ON AIR, 소리 크기에 맞춰 파형·말하는 사람 표시
    const stage = $('.pstage'), cv = $('.pstage canvas'), rings = root.querySelectorAll('.pstage .ring');
    $('.pstage .lt').textContent = data.title || '';
    $('.pstage .ep').textContent = (data.ep || 'EP. 01') + ' · 네잎클로버 라이브러리';
    if (data.neon) $('.pstage .neon').textContent = data.neon;
    if (data.photo) { stage.classList.add('photo'); $('.pstage img.photo').src = data.photo; }
    const tags = root.querySelectorAll('.pstage .nm');
    $('.pstage .big').onclick = () => audio.play();
    const spk = data.speakers || [];   // [[시작초, 끝초, 0|1], ...] 있으면 그 사람 테두리를 켠다
    let an = null, buf = null, ctx = null;
    const setupAudio = () => {
      if (ctx) { if (ctx.state === 'suspended') ctx.resume(); return; }
      try {
        ctx = new (window.AudioContext || window.webkitAudioContext)();
        const srcNode = ctx.createMediaElementSource(audio);
        an = ctx.createAnalyser(); an.fftSize = 128; buf = new Uint8Array(an.frequencyBinCount);
        srcNode.connect(an); an.connect(ctx.destination);
      } catch (e) { an = null; }
    };
    const draw = () => {
      const w = cv.clientWidth, h = cv.clientHeight;
      if (cv.width !== w * 2) { cv.width = w * 2; cv.height = h * 2; }
      const g = cv.getContext('2d'); g.clearRect(0, 0, cv.width, cv.height);
      let lvl = 0;
      const n = 64, bw = cv.width / n;
      for (let i = 0; i < n; i++) {
        let v = 0;
        const k = Math.abs(i - n / 2 + 0.5) / (n / 2);   // 가운데가 낮은 음, 양옆으로 높은 음 (좌우 대칭)
        if (an && !audio.paused) { if (i === 0) an.getByteFrequencyData(buf); v = buf[Math.floor(k * buf.length * 0.6)] / 255; }
        else if (!audio.paused) { v = 0.25 + 0.2 * Math.sin(Date.now() / 180 + i); }
        lvl += v;
        const bh = Math.max(2, v * cv.height * 0.9);
        g.fillStyle = `rgba(255,179,92,${0.35 + v * 0.6})`;
        g.fillRect(i * bw + bw * 0.2, cv.height - bh, bw * 0.6, bh);
      }
      lvl /= n;
      const t = audio.currentTime;
      const seg = spk.find(x => t >= x[0] && t < x[1]);
      rings.forEach((r, i) => {
        const on = !audio.paused && (seg ? seg[2] === i : lvl > 0.12);
        r.classList.toggle('on', on);
        if (tags[i]) tags[i].classList.toggle('on', on);
        r.style.transform = `translate(-50%,-50%) scale(${on ? 1 + lvl * 0.35 : 1})`;
      });
      $('.pstage .tm').textContent = `${fmt(t)}${isFinite(audio.duration) ? ' / ' + fmt(audio.duration) : ''}`;
      requestAnimationFrame(draw);
    };
    requestAnimationFrame(draw);
    audio.addEventListener('play', () => { setupAudio(); stage.classList.add('playing'); });
    audio.addEventListener('pause', () => stage.classList.remove('playing'));
    audio.addEventListener('ended', () => stage.classList.remove('playing'));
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
      fb.textContent = (ok ? '맞혔어요. ' : `아쉬워요. 정답은 ${c.answer + 1}번이에요. `) + c.explain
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

JS = JS.replace("__STAGE__", STAGE)
_player = st.components.v2.component("clover_podcast_player", css=CSS, js=JS)


def podcast_player(*, key: str, src: str, title: str, subtitle: str, cues: list[dict],
                   popups: bool, answers: dict | None, speakers: list | None = None, ep: str = "EP. 01", neon: str = "", photo: str = "") -> dict:
    """반환: {"answers": {qid: {"choice": i, "correct": bool} | {"skipped": True}}, "started": bool}"""
    payload = {
        "src": src, "title": title, "subtitle": subtitle, "popups": popups,
        "answers": answers or {},
        "cues": [{k: q[k] for k in ("id", "t", "listener", "question", "options", "answer", "explain")}
                 for q in cues],
        "speakers": speakers or [],
        "ep": ep,
        "neon": neon,
        "photo": photo,
    }
    r = _player(key=key, data=payload, on_answers_change=lambda: None, on_started_change=lambda: None)
    return {"answers": getattr(r, "answers", None) or {}, "started": bool(getattr(r, "started", False))}


def stage_preview(title: str, note: str, photo: str = "") -> None:
    """음원이 아직 없을 때: 같은 무대를 멈춘 화면으로 보여 주고 '곧 공개'를 띄운다."""
    css = CSS.split("/* 비디오 팟캐스트처럼 보이는 무대 (12/14) */")[1]
    html = (STAGE.replace('<b class="lt"></b>', f'<b class="lt">{title}</b>')
            .replace('<div class="pstage">', '<div class="pstage photo">' if photo else '<div class="pstage">')
            .replace('<img class="photo"', f'<img class="photo" src="{photo}"' if photo else '<img class="photo"')
            .replace('<button class="big" aria-label="재생"></button>',
                     f'<div class="soon">곧 공개 · {note}</div>'))
    st.markdown(f"<style>{css} .pstage .soon {{ position:absolute; left:50%; top:50%; transform:translate(-50%,-50%);"
                " background:rgba(10,12,14,.82); color:#fff; font-size:.86rem; font-weight:700; border-radius:8px; padding:10px 16px;"
                " border:1px solid rgba(255,255,255,.18); white-space:nowrap; }} .pstage {{ border-radius:12px; }}</style>"
                + " ".join(html.split()), unsafe_allow_html=True)
