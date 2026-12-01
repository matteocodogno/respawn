// The hero "video": a scripted animation from the problem to respawn, drawn in the DOM.
// Everything on screen is a pure function of the time t, so the player can pause, seek
// and jump to a chapter, and the same frame comes out every time.
(() => {
  const D = 57;
  const CHAPTERS = [
    [0, 'Game over'], [10.5, 'Respawn'], [15, 'Markdown'], [22.5, 'Git'], [26.5, 'Decks'],
    [31, 'Terminals'], [36, 'The room'], [42.5, 'Quiz'], [48, 'Presenter'], [51.5, 'Start'],
  ];

  const root = document.querySelector('[data-player]');
  if (!root) return;
  const stage = root.querySelector('.stage');

  // ── helpers ────────────────────────────────────────────────────────────────
  const clamp = x => Math.max(0, Math.min(1, x));
  const p = (lt, s, d) => clamp((lt - s) / d);
  const out3 = x => 1 - Math.pow(1 - x, 3);
  const inOut = x => (x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
  const back = x => (x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.70158 * Math.pow(x - 1, 3) + 1.70158 * Math.pow(x - 1, 2));
  const lerp = (a, b, k) => a + (b - a) * k;
  const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

  /** pop in: scale with overshoot, from time s */
  function pop(el, lt, s, d = .38, extra = '') {
    const k = p(lt, s, d);
    el.style.opacity = k > 0 ? Math.min(1, k * 3) : 0;
    el.style.transform = `${extra} scale(${back(k)})`;
  }
  /** slide in from (dx, dy) and fade, from time s */
  function slide(el, lt, s, dx, dy, d = .45, extra = '') {
    const k = out3(p(lt, s, d));
    el.style.opacity = k;
    el.style.transform = `${extra} translate(${(1 - k) * dx}px, ${(1 - k) * dy}px)`;
  }
  function show(el, on) { el.style.opacity = on ? 1 : 0; }
  function typeText(el, text, k) {
    const n = Math.round(text.length * clamp(k));
    if (el._n !== n) { el._n = n; el.textContent = text.slice(0, n); }
    return n;
  }

  const $ = (sel, ctx = stage) => ctx.querySelector(sel);
  const $$ = (sel, ctx = stage) => [...ctx.querySelectorAll(sel)];

  // ── the scenes' markup ─────────────────────────────────────────────────────
  const FILES = ['talk.pptx', 'talk_FINAL.pptx', 'talk_FINAL_v2.pptx', 'talk_FINAL_v2_fixed.key',
    'talk_FINAL (1).pptx', 'talk_USE_THIS_ONE.pptx'];
  const MD = `---
title: Run the room
kicker: Live_
---

::: cards cols=3
- icon: poll
  title: Polls
- icon: chat
  title: Questions
- icon: quiz
  title: Live quiz
:::`;
  const DIFF = [
    [' ', '$ git diff slides/02-room.md', 'cmd'],
    [' ', '@@ -1,7 +1,9 @@', 'hunk'],
    [' ', ' kicker: Live_', ''],
    ['-', '-title: Q&A', 'del'],
    ['+', '+title: Run the room', 'add'],
    [' ', ' ::: cards cols=3', ''],
    ['+', '+- icon: quiz', 'add'],
    ['+', '+  title: Live quiz', 'add'],
  ];
  const TERM = `$ respawn build
✓ talk        18 slides
✓ workshop    42 slides
0 errors · built in 41 ms`;
  const CTA = [
    '$ brew install matteocodogno/respawn/respawn',
    '$ respawn new my-talk && cd my-talk',
    '$ respawn serve --dev',
  ];
  const LEADERS = [['ada', 2780], ['linus', 2410], ['grace', 1990], ['alan', 1460]];

  // a deterministic fake QR code
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const qr = Array.from({ length: 21 * 21 }, (_, i) => {
    const x = i % 21, y = (i / 21) | 0;
    const finder = (fx, fy) => x >= fx && x < fx + 7 && y >= fy && y < fy + 7;
    if (finder(0, 0) || finder(14, 0) || finder(0, 14)) {
      const lx = x % 14 >= 7 ? x - 14 : x % 14, ly = y % 14 >= 7 ? y - 14 : y % 14;
      const ax = x >= 14 ? x - 14 : x, ay = y >= 14 ? y - 14 : y;
      const r = Math.max(Math.abs(ax - 3), Math.abs(ay - 3));
      return r !== 2 ? '<i></i>' : '<i class="o"></i>';
    }
    return rnd() > .5 ? '<i></i>' : '<i class="o"></i>';
  }).join('');

  const deckCard = (n, cls = '') => `<div class="mini ${cls}"><b>${String(n).padStart(2, '0')}</b><span></span><span></span></div>`;

  stage.innerHTML = `
  <div class="bg"></div>

  <section class="sc" data-sc="files">
    <div class="win desk">
      <div class="win-bar"><i></i><i></i><i></i><span>~/Desktop/talk</span></div>
      <div class="files">${FILES.map(f => `<div class="file"><div class="doc"><b>${f.endsWith('key') ? 'KEY' : 'PPT'}</b></div><span>${esc(f)}</span></div>`).join('')}</div>
    </div>
    <div class="stamp" data-k="stamp">WHICH ONE IS FINAL?</div>
    <div class="cap">Your talk lives in… which file?</div>
  </section>

  <section class="sc" data-sc="demo">
    <div class="projector">
      <div class="fake-slide"><div class="fk">Live demo</div><div class="ft">IT WORKS ON MY MACHINE</div></div>
      <div class="fake-term"><div class="win-bar"><i></i><i></i><i></i><span>Terminal — 80×24</span></div><pre>$ ./demo.sh --really
Building… done
Error: port 3000 already in use
$ kill -9 ????
$ █</pre></div>
      <div class="alttab">${['Slides', 'Browser', 'Terminal', 'Notes', 'Mail'].map(n => `<div class="tab"><div></div><span>${n}</span></div>`).join('')}<div class="tab-hl"></div></div>
    </div>
    <div class="bubble b1">Can you zoom in?</div>
    <div class="bubble b2">Which window?</div>
    <div class="cap">The demo: alt-tab and pray</div>
  </section>

  <section class="sc" data-sc="crowd">
    <div class="projector small"><div class="fake-slide"><div class="ft">ANY QUESTIONS?</div></div></div>
    <div class="crowd">${Array.from({ length: 21 }, (_, i) => `<div class="head" style="--i:${i}"><i></i></div>`).join('')}</div>
    <div class="zzz">z<span>z</span><span>z</span></div>
    <div class="cap">The room: somewhere else</div>
    <div class="gameover"><span>GAME OVER</span></div>
  </section>

  <section class="sc" data-sc="respawn">
    <div class="scan"></div>
    <div class="continue">CONTINUE? <b>3</b></div>
    <img class="heart" src="img/respawn-icon.svg" alt="">
    <div class="oneup">1UP</div>
    <img class="wordmark" src="img/respawn-wordmark-dark.svg" alt="respawn">
    <div class="tagline"></div>
  </section>

  <section class="sc" data-sc="md">
    <div class="win editor">
      <div class="win-bar"><i></i><i></i><i></i><span>slides/02-room.md</span></div>
      <pre class="code"></pre>
    </div>
    <div class="slide preview">
      <div class="s-kicker">Live_</div>
      <div class="s-title">RUN THE ROOM</div>
      <div class="s-cards">
        <div class="s-card c1"><div class="ico">▮▮▯</div><b>POLLS</b><span></span><span></span></div>
        <div class="s-card c2"><div class="ico">❝</div><b>QUESTIONS</b><span></span><span></span></div>
        <div class="s-card c3"><div class="ico">?</div><b>LIVE QUIZ</b><span></span><span></span></div>
      </div>
      <div class="s-foot"><span>RESPAWN // FIELD MANUAL</span><i></i></div>
    </div>
    <div class="chip reload"><b>respawn serve --dev</b> reloads while you type</div>
    <div class="cap">1 · Write it in Markdown</div>
  </section>

  <section class="sc" data-sc="git">
    <div class="win diff"><div class="win-bar"><i></i><i></i><i></i><span>zsh</span></div>
      <div class="lines">${DIFF.map(([, l, c]) => `<div class="dl ${c}">${esc(l)}</div>`).join('')}</div>
    </div>
    <div class="pr">
      <div class="pr-h"><span class="pr-n">#42</span> slides: run the room with a live quiz</div>
      <div class="pr-row"><i class="ok"></i> respawn build — 0 errors</div>
      <div class="pr-row"><i class="ok"></i> 2 files changed, +9 −1</div>
      <div class="approved">APPROVED ✓</div>
    </div>
    <div class="cap">2 · Review it like code</div>
  </section>

  <section class="sc" data-sc="decks">
    <div class="src-label">slides/</div>
    <div class="src">${[1, 2, 3, 4, 5, 6].map(n => deckCard(n, 'ghost')).join('')}</div>
    ${[1, 2, 3, 4, 5, 6].map(n => deckCard(n, `w w${n}`)).join('')}
    ${[1, 3, 5, 6].map((n, i) => deckCard(n, `t t${i}`)).join('')}
    <div class="deck-label dl-t">TALK<small>20 min · 4 slides</small></div>
    <div class="deck-label dl-w">WORKSHOP<small>full day · every slide</small></div>
    <div class="yaml">decks: [talk, workshop]</div>
    <div class="cap">3 · One source, many decks</div>
  </section>

  <section class="sc" data-sc="term">
    <div class="slide lab">
      <div class="s-kicker green">Lab_</div>
      <div class="s-title">TRY IT IN THE TERMINAL</div>
      <p class="s-text">Every command on a lab slide goes to the terminal's history.</p>
      <div class="s-cmd">$ respawn build</div>
      <div class="live-term"><div class="lt-bar"><span>LIVE TERMINAL</span><i></i><i></i><i></i></div><pre></pre></div>
      <div class="keycap up">↑</div>
      <div class="s-foot"><span>RESPAWN // FIELD MANUAL</span><i></i></div>
    </div>
    <div class="cap">4 · Live terminals, on the slide</div>
  </section>

  <section class="sc" data-sc="room">
    <div class="slide poll">
      <div class="s-kicker">Poll_</div>
      <div class="s-title">TABS OR SPACES?</div>
      <div class="bars">
        <div class="bar"><span>Spaces</span><i style="--c:var(--cyan)"></i><b>0</b></div>
        <div class="bar"><span>Tabs</span><i style="--c:var(--magenta)"></i><b>0</b></div>
        <div class="bar"><span>Whatever the linter says</span><i style="--c:var(--yellow)"></i><b>0</b></div>
      </div>
      <div class="qchip">❝ 1 question</div>
    </div>
    <div class="join"><div class="qr">${qr}</div><div><small>JOIN THE SESSION</small><b>GCC7R</b><em class="viewers">0 connected</em></div></div>
    ${[0, 1, 2].map(i => `<div class="phone ph${i}"><div class="notch"></div><div class="ph-slide">TABS OR SPACES?</div>
      <div class="ph-opt">Spaces</div><div class="ph-opt">Tabs</div><div class="ph-opt">Whatever the linter says</div></div>`).join('')}
    <div class="bubble q">Can I bring my own theme?</div>
    <div class="cap">5 · The room follows along</div>
  </section>

  <section class="sc" data-sc="quiz">
    <div class="slide quizs">
      <div class="s-kicker magenta">Quiz_</div>
      <div class="s-title q">WHICH SEPARATOR SPLITS THE COLUMNS OF <code>cols</code>?</div>
      <div class="timer"><i></i><b>15</b></div>
      <div class="opts">
        ${['---', '+++', ':::', '|||'].map((o, i) => `<div class="opt o${i}"><b>${'ABCD'[i]}</b><code>${o}</code><em>0</em></div>`).join('')}
      </div>
      <div class="board"><div class="bh">LEADERBOARD</div>${LEADERS.map(([n], i) => `<div class="row r${i}"><b>${i + 1}</b><span>${n}</span><em>0</em></div>`).join('')}</div>
    </div>
    <div class="cap">6 · A live quiz, game-show style</div>
  </section>

  <section class="sc" data-sc="tools">
    <div class="tile t-notes"><div class="kc">s</div><h4>SPEAKER NOTES</h4><div class="notes"><div class="n-cur"></div><div class="n-side"><i></i><i></i></div><p>Ask who has run a quiz before. Then press Enter.</p></div></div>
    <div class="tile t-timer"><div class="kc">m</div><h4>TIMERS</h4><div class="big timer-v">05:00</div></div>
    <div class="tile t-coffee"><div class="kc">c</div><h4>BREAKS</h4><div class="coffee">☕ COFFEE BREAK<b class="coffee-v">15:00</b><small>back at 10:45</small></div></div>
    <div class="tile t-pdf"><div class="kc">e</div><h4>PDF EXPORT</h4><div class="pdf"><div class="pg"></div><div class="pg"></div><div class="pg"></div><span>talk.pdf · 16:9 · no margins</span></div></div>
    <div class="cap">7 · Everything the presenter needs</div>
  </section>

  <section class="sc" data-sc="cta">
    <div class="win cta-term"><div class="win-bar"><i></i><i></i><i></i><span>zsh</span></div><pre></pre></div>
    <img class="cta-logo" src="img/respawn-logo-dark.svg" alt="respawn">
    <div class="press">PRESS START →</div>
  </section>`;

  // ── the timeline ───────────────────────────────────────────────────────────
  const scenes = [];
  const scene = (name, a, b, fn) => scenes.push({ el: $(`[data-sc="${name}"]`), a, b, fn, name });

  // caption: pops at the start of each scene
  const capOf = el => $('.cap', el);

  scene('files', 0, 3.6, (lt, el) => {
    pop($('.desk', el), lt, 0, .5);
    $$('.file', el).forEach((f, i) => pop(f, lt, .4 + i * .28, .35));
    pop($('.stamp', el), lt, 2.3, .3, 'rotate(-8deg)');
    slide(capOf(el), lt, .15, -40, 0);
  });

  scene('demo', 3.6, 7.2, (lt, el) => {
    slide($('.projector', el), lt, 0, 0, 30, .4);
    const at = $('.alttab', el), hl = $('.tab-hl', el), term = $('.fake-term', el);
    const tab = lt > .9 && lt < 2.2;
    show(at, tab);
    const step = Math.min(4, Math.floor(p(lt, .9, 1.2) * 5));
    hl.style.transform = `translateX(${step * 128}px)`;
    show(term, lt >= 2.2);
    $('.fake-slide', el).style.opacity = lt >= 2.2 ? .15 : 1;
    pop($('.b1', el), lt, 2.5, .3);
    pop($('.b2', el), lt, 2.9, .3);
    slide(capOf(el), lt, .15, -40, 0);
  });

  scene('crowd', 7.2, 10.5, (lt, el) => {
    slide($('.projector', el), lt, 0, 0, -20, .4);
    $$('.head', el).forEach((h, i) => {
      slide(h, lt, .1 + (i % 7) * .05 + ((i / 7) | 0) * .08, 0, 40, .4);
      h.classList.toggle('lit', lt > .9 + ((i * 37) % 11) * .06);
    });
    pop($('.zzz', el), lt, 1.3, .4);
    slide(capOf(el), lt, .15, -40, 0);
    const g = $('.gameover', el);
    const k = p(lt, 2.15, .25);
    g.style.opacity = k;
    g.classList.toggle('glitch', lt > 2.15 && lt < 2.7);
    $('span', g).style.transform = `scale(${lerp(1.6, 1, out3(k))})`;
  });

  scene('respawn', 10.5, 15, (lt, el) => {
    const c = $('.continue', el);
    show(c, lt < 1.9);
    $('b', c).textContent = String(3 - Math.min(2, Math.floor(lt / .62)));
    c.classList.toggle('blink', Math.floor(lt * 4) % 2 === 0);
    pop($('.heart', el), lt, 1.9, .5);
    const u = $('.oneup', el), ku = p(lt, 1.95, 1);
    u.style.opacity = ku > 0 ? 1 - Math.max(0, ku - .6) / .4 : 0;
    u.style.transform = `translateY(${-out3(ku) * 90}px)`;
    const w = $('.wordmark', el), kw = out3(p(lt, 2.75, .5));
    w.style.opacity = kw;
    w.style.transform = `translateX(${(1 - kw) * 60}px)`;
    // heart and word slide together into the lockup
    const kh = inOut(p(lt, 2.35, .45));
    $('.heart', el).style.left = `${lerp(560, 255, kh)}px`;
    typeText($('.tagline', el), 'Slide decks as code. With an extra life.', p(lt, 3.1, 1.1));
  });

  const mdEvents = {
    title: MD.indexOf('Run the room') + 12, kicker: MD.indexOf('Live_') + 5,
    c1: MD.indexOf('Polls') + 5, c2: MD.indexOf('Questions') + 9, c3: MD.indexOf('Live quiz') + 9,
  };
  scene('md', 15, 22.5, (lt, el) => {
    slide($('.editor', el), lt, 0, -60, 0, .45);
    slide($('.preview', el), lt, .15, 60, 0, .45);
    const code = $('.code', el);
    const n = Math.round(MD.length * p(lt, .6, 4.4));
    if (code._n !== n) {
      code._n = n;
      code.innerHTML = highlightMd(MD.slice(0, n)) + '<span class="caret"></span>';
    }
    const at = e => (n >= mdEvents[e] ? lt : -1);
    const since = e => {
      if (n < mdEvents[e]) return -1;
      // time the event happened, from the typing speed
      return .6 + 4.4 * (mdEvents[e] / MD.length);
    };
    [['title', '.s-title'], ['kicker', '.s-kicker'], ['c1', '.c1'], ['c2', '.c2'], ['c3', '.c3']].forEach(([e, sel]) => {
      const t0 = since(e);
      pop($(sel, el), at(e), t0 < 0 ? 99 : t0, .35);
    });
    slide($('.reload', el), lt, 5.4, 0, 30, .4);
    slide(capOf(el), lt, .15, -40, 0);
  });

  scene('git', 22.5, 26.5, (lt, el) => {
    slide($('.diff', el), lt, 0, 0, 40, .4);
    $$('.dl', el).forEach((d, i) => slide(d, lt, .35 + i * .16, -20, 0, .25));
    slide($('.pr', el), lt, 1.8, 60, 0, .4);
    pop($('.approved', el), lt, 2.6, .3, 'rotate(-10deg)');
    slide(capOf(el), lt, .15, -40, 0);
  });

  scene('decks', 26.5, 31, (lt, el) => {
    const SRC = n => [176 + (n - 1) * 160, 120];
    slide($('.src-label', el), lt, 0, 0, -20, .3);
    $$('.ghost', el).forEach((g, i) => pop(g, lt, .1 + i * .08, .3));
    const k = inOut(p(lt, 1.1, 1));
    $$('.w', el).forEach((c, i) => {
      const [sx, sy] = SRC(i + 1);
      const tx = 720 + i * 26, ty = 330 + i * 12;
      c.style.opacity = lt > 1.05 ? 1 : 0;
      c.style.transform = `translate(${lerp(sx, tx, k)}px, ${lerp(sy, ty, k)}px) rotate(${lerp(0, -6 + i * 2.4, k)}deg)`;
    });
    [1, 3, 5, 6].forEach((n, i) => {
      const c = $(`.t${i}`, el);
      const [sx, sy] = SRC(n);
      const tx = 250 + i * 30, ty = 340 + i * 14;
      const kk = inOut(p(lt, 1.25 + i * .06, 1));
      c.style.opacity = lt > 1.2 ? 1 : 0;
      c.style.transform = `translate(${lerp(sx, tx, kk)}px, ${lerp(sy, ty, kk)}px) rotate(${lerp(0, -5 + i * 3, kk)}deg)`;
    });
    pop($('.dl-t', el), lt, 2.3, .3);
    pop($('.dl-w', el), lt, 2.45, .3);
    slide($('.yaml', el), lt, 2.8, 0, 20, .35);
    slide(capOf(el), lt, .15, -40, 0);
  });

  scene('term', 31, 36, (lt, el) => {
    slide($('.lab', el), lt, 0, 0, 40, .45);
    const pre = $('.live-term pre', el);
    if (lt < 1.9) typeText(pre, TERM.split('\n')[0], p(lt, .9, .9));
    const lines = TERM.split('\n');
    const shown = lt < 1.9 ? 1 : Math.min(lines.length, 1 + Math.floor((lt - 1.9) / .35) + 1);
    if (lt >= 1.9 && pre._shown !== shown) {
      pre._shown = shown; pre._n = -1;
      pre.innerHTML = lines.slice(0, shown).map((l, i) => (i === 0 ? esc(l) : `<span class="${l.startsWith('✓') ? 'ok' : 'dim'}">${esc(l)}</span>`)).join('\n');
    } else if (lt < 1.9) pre._shown = 0;
    pop($('.up', el), lt, 3.4, .3);
    slide(capOf(el), lt, .15, -40, 0);
  });

  scene('room', 36, 42.5, (lt, el) => {
    slide($('.poll', el), lt, 0, -40, 0, .45);
    pop($('.join', el), lt, .35, .35);
    $$('.phone', el).forEach((ph, i) => {
      slide(ph, lt, .9 + i * .25, 0, 260, .55, `rotate(${[-6, 2, 7][i]}deg)`);
      $$('.ph-opt', ph).forEach((o, j) => o.classList.toggle('on', lt > 2.4 + i * .3 && j === [0, 2, 0][i]));
    });
    const v = Math.round(clamp(p(lt, .9, 1.5)) * 87);
    $('.viewers', el).textContent = `${v} connected`;
    const votes = [52, 18, 17];
    $$('.bar', el).forEach((b, i) => {
      const k = out3(p(lt, 2.4, 2));
      b.querySelector('i').style.width = `${votes[i] * k * 1.6}%`;
      b.querySelector('b').textContent = Math.round(votes[i] * k);
    });
    const q = $('.q', el), kq = p(lt, 4.3, .4);
    pop(q, lt, 4.3, .35);
    if (lt > 5.4) { const kk = inOut(p(lt, 5.4, .5)); q.style.transform = `translate(${-kk * 250}px, ${kk * 10}px) scale(${1 - kk * .6})`; q.style.opacity = 1 - kk; }
    pop($('.qchip', el), lt, 5.85, .3);
    slide(capOf(el), lt, .15, -40, 0);
    void kq;
  });

  scene('quiz', 42.5, 48, (lt, el) => {
    slide($('.quizs', el), lt, 0, 0, 40, .45);
    $$('.opt', el).forEach((o, i) => pop(o, lt, .6 + i * .12, .3));
    const kt = p(lt, 1.1, 1.8);
    const tm = $('.timer', el);
    pop(tm, lt, .9, .3);
    $('i', tm).style.transform = `scaleX(${1 - kt})`;
    $('b', tm).textContent = String(Math.ceil(15 * (1 - kt)));
    const reveal = lt > 3;
    const counts = [9, 61, 14, 3];
    $$('.opt', el).forEach((o, i) => {
      o.classList.toggle('right', reveal && i === 1);
      o.classList.toggle('wrong', reveal && i !== 1);
      $('em', o).textContent = reveal ? counts[i] : '';
    });
    const board = $('.board', el);
    slide(board, lt, 3.7, 80, 0, .45);
    $('.opts', el).style.opacity = 1 - .75 * p(lt, 3.7, .4);
    $$('.row', el).forEach((r, i) => {
      slide(r, lt, 3.9 + i * .12, 40, 0, .3);
      $('em', r).textContent = Math.round(LEADERS[i][1] * out3(p(lt, 4 + i * .12, .8)));
    });
    slide(capOf(el), lt, .15, -40, 0);
  });

  scene('tools', 48, 51.5, (lt, el) => {
    $$('.tile', el).forEach((t, i) => pop(t, lt, .1 + i * .18, .4));
    const sec = 300 - Math.floor(Math.max(0, lt - .6) * 2);
    $('.timer-v', el).textContent = `0${Math.floor(sec / 60)}:${String(sec % 60).padStart(2, '0')}`;
    const cs = 900 - Math.floor(Math.max(0, lt - .8) * 3);
    $('.coffee-v', el).textContent = `${Math.floor(cs / 60)}:${String(cs % 60).padStart(2, '0')}`;
    $$('.pg', el).forEach((g, i) => slide(g, lt, 1.2 + i * .15, 0, -30, .3, `rotate(${(i - 1) * 6}deg)`));
    slide(capOf(el), lt, .15, -40, 0);
  });

  scene('cta', 51.5, D + 1, (lt, el) => {
    slide($('.cta-term', el), lt, 0, 0, 40, .4);
    const pre = $('pre', el);
    const parts = [[.4, 1.4], [2, .9], [3.1, .6]];
    const txt = CTA.map((c, i) => c.slice(0, Math.round(c.length * p(lt, parts[i][0], parts[i][1])))).filter(Boolean);
    const s = txt.join('\n');
    if (pre._s !== s) { pre._s = s; pre.textContent = s; }
    pop($('.cta-logo', el), lt, 3.9, .45);
    const pr = $('.press', el);
    pop(pr, lt, 4.4, .35);
    pr.classList.toggle('blink', lt > 4.8 && Math.floor(lt * 2.2) % 2 === 0);
  });

  function highlightMd(s) {
    return s.split('\n').map(l => {
      const e = esc(l);
      if (/^---/.test(l)) return `<span class="hl-dim">${e}</span>`;
      if (/^:::/.test(l)) return `<span class="hl-fence">${e}</span>`;
      const m = e.match(/^(\s*-?\s*)([a-z]+)(:)(.*)$/);
      if (m) return `${m[1]}<span class="hl-key">${m[2]}</span>${m[3]}<span class="hl-val">${m[4]}</span>`;
      return e;
    }).join('\n');
  }

  // ── the player ─────────────────────────────────────────────────────────────
  const FADE = .35;
  function render(t) {
    for (const s of scenes) {
      const on = t >= s.a - .001 && t < s.b;
      if (!on) { if (s.el.style.visibility !== 'hidden') { s.el.style.visibility = 'hidden'; } continue; }
      s.el.style.visibility = 'visible';
      const lt = t - s.a;
      const fin = s.name === 'cta' ? 1 : clamp((s.b - t) / FADE);
      s.el.style.opacity = Math.min(clamp(lt / FADE + .001), fin);
      s.fn(lt, s.el);
    }
    stage.dataset.dark = t >= 10.5 && t < 12.4 ? '1' : '0';
    bar.style.transform = `scaleX(${t / D})`;
    time.textContent = `${fmt(t)} / ${fmt(D)}`;
    const ci = CHAPTERS.reduce((a, c, i) => (t >= c[0] ? i : a), 0);
    chapBtns.forEach((b, i) => b.classList.toggle('on', i === ci));
    track.setAttribute('aria-valuenow', Math.round(t));
    track.setAttribute('aria-valuetext', `${CHAPTERS[ci][1]}, ${fmt(t)}`);
  }
  const fmt = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

  let t = 0, playing = false, last = 0, userPaused = false, ended = false;

  // ── sound: effects at fixed times, played as the time passes them ───────────
  const CUES = [];
  const at = (time, name) => CUES.push([time, name]);
  const every = (a, b, step, name) => { for (let x = a; x < b; x += step) at(x, name); };
  FILES.forEach((_, i) => at(.4 + i * .28, 'pop'));
  at(2.3, 'stamp');
  at(4.5, 'whoosh'); [1, 2, 3, 4].forEach(k => at(4.5 + k * .24, 'tick')); at(5.8, 'error');
  at(6.1, 'pop'); at(6.5, 'pop');
  at(9.35, 'gameover');
  [10.52, 11.12, 11.74].forEach(x => at(x, 'count'));
  at(12.4, 'levelup'); at(13.25, 'whoosh');
  every(15.6, 20, .09, 'key');
  Object.values(mdEvents).forEach(c => at(15.6 + 4.4 * (c / MD.length), 'pop'));
  at(20.4, 'blip');
  DIFF.forEach((_, i) => at(22.85 + i * .16, 'tick'));
  at(24.3, 'whoosh'); at(25.1, 'stamp'); at(25.2, 'chime');
  [0, 1, 2, 3, 4, 5].forEach(i => at(26.6 + i * .08, 'tick'));
  at(27.6, 'whoosh'); at(28.8, 'pop'); at(28.95, 'pop'); at(29.3, 'blip');
  every(31.9, 32.8, .08, 'key');
  [32.9, 33.25].forEach(x => at(x, 'tick')); at(33.6, 'chime'); at(34.4, 'pop');
  at(36.35, 'pop'); [36.9, 37.15, 37.4].forEach(x => at(x, 'whoosh'));
  [38.4, 38.7, 39].forEach(x => at(x, 'tick')); at(40.3, 'pop'); at(41.85, 'chime');
  [0, 1, 2, 3].forEach(i => at(43.1 + i * .12, 'pop'));
  for (let n = 14; n >= 0; n--) at(43.6 + 1.8 * (1 - n / 15), 'tick');
  at(45.5, 'correct'); at(46.2, 'levelup');
  [0, 1, 2, 3].forEach(i => at(48.1 + i * .18, 'pop'));
  every(51.9, 53.3, .07, 'key'); every(53.5, 54.4, .07, 'key'); every(54.6, 55.2, .07, 'key');
  at(55.4, 'oneup'); at(55.9, 'start');
  function cue(from, to) {
    const sfx = window.respawnSfx;
    if (!sfx || !sfx.on) return;
    for (const [ct, name] of CUES) if (ct > from && ct <= to) sfx.play(name);
  }

  const sound = root.querySelector('.pl-sound');
  const showSound = () => {
    const on = !!(window.respawnSfx && window.respawnSfx.on);
    sound.setAttribute('aria-pressed', on);
    sound.querySelector('span').textContent = on ? 'Sound on' : 'Sound off';
  };
  if (window.respawnSfx) {
    sound.addEventListener('click', () => {
      window.respawnSfx.set(!window.respawnSfx.on);
      showSound();
      if (window.respawnSfx.on && !playing) { userPaused = false; play(); }
    });
    showSound();
  } else sound.hidden = true;

  const btn = root.querySelector('.pl-play');
  const track = root.querySelector('.pl-track');
  const bar = root.querySelector('.pl-bar');
  const time = root.querySelector('.pl-time');
  const chaps = root.querySelector('.pl-chapters');
  track.insertAdjacentHTML('beforeend', CHAPTERS.slice(1).map(([t]) => `<i class="tick" style="left:${(t / D) * 100}%"></i>`).join(''));
  chaps.innerHTML = CHAPTERS.map(([t, l], i) => `<button type="button" data-t="${t}"><b>${String(i + 1).padStart(2, '0')}</b>${l}</button>`).join('');
  const chapBtns = [...chaps.querySelectorAll('button')];
  track.setAttribute('aria-valuemax', D);

  function frame(now) {
    if (!playing) return;
    const prev = t;
    t = Math.min(D, t + (now - last) / 1000);
    last = now;
    render(t);
    if (t - prev < .5) cue(prev, t);   // a long gap (a background tab) plays nothing
    if (t >= D) { pause(); ended = true; root.classList.add('ended'); return; }
    requestAnimationFrame(frame);
  }
  function play() {
    if (playing) return;
    if (t >= D) { t = 0; }
    ended = false; root.classList.remove('ended');
    playing = true; root.classList.add('playing');
    btn.setAttribute('aria-label', 'Pause');
    last = performance.now();
    requestAnimationFrame(frame);
  }
  function pause() {
    playing = false; root.classList.remove('playing');
    btn.setAttribute('aria-label', t >= D ? 'Replay' : 'Play');
  }
  function seek(nt) {
    t = Math.max(0, Math.min(D - .01, nt));
    ended = false; root.classList.remove('ended');
    render(t);
  }

  btn.addEventListener('click', () => {
    if (window.respawnSfx && window.respawnSfx.on) window.respawnSfx.play('blip');   // wakes the audio up on this click
    if (playing) { pause(); userPaused = true; } else { userPaused = false; play(); }
  });
  stage.addEventListener('click', () => btn.click());
  chaps.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    seek(+b.dataset.t + .01); userPaused = false; play();
  });
  let dragging = false;
  const seekAt = e => { const r = track.getBoundingClientRect(); seek(((e.clientX - r.left) / r.width) * D); };
  track.addEventListener('pointerdown', e => { dragging = true; track.setPointerCapture(e.pointerId); seekAt(e); });
  track.addEventListener('pointermove', e => dragging && seekAt(e));
  track.addEventListener('pointerup', () => { dragging = false; });
  track.addEventListener('keydown', e => {
    const step = { ArrowRight: 3, ArrowLeft: -3, PageDown: 10, PageUp: -10 }[e.key];
    if (step) { e.preventDefault(); seek(t + step); }
    if (e.key === 'Home') seek(0);
    if (e.key === 'End') seek(D - .01);
  });
  root.addEventListener('keydown', e => {
    if (e.key === ' ' && (e.target === root || e.target === stage)) { e.preventDefault(); btn.click(); }
  });

  // fit the 1280×720 stage to the player
  const fit = () => { stage.style.transform = `scale(${stage.parentElement.clientWidth / 1280})`; };
  new ResizeObserver(fit).observe(stage.parentElement);
  fit();

  // autoplay while on screen, unless the visitor asked for less motion
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const params = new URLSearchParams(location.search);
  if (params.has('t')) seek(+params.get('t'));
  else if (still) seek(D - .05); else seek(0);
  if (!still && !params.has('t')) {
    new IntersectionObserver(([e]) => {
      if (e.isIntersecting && !userPaused && !ended) play();
      else if (!e.isIntersecting) pause();
    }, { threshold: .25 }).observe(root);
  }
  window.respawnHero = { seek, play, pause, D };
})();
