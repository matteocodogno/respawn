// 8-bit sound effects for the hero animation, synthesised with Web Audio: no files.
// Off until the visitor turns them on (browsers only allow sound after a click anyway);
// the choice is remembered in this browser.
(() => {
  let ctx = null, master = null, on = false;
  try { on = localStorage.getItem('respawn-sound') === 'on'; } catch { /* private mode */ }

  function ensure() {
    if (!ctx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return null;
      ctx = new AC();
      master = ctx.createGain();
      master.gain.value = .55;
      master.connect(ctx.destination);
    }
    if (ctx.state === 'suspended') ctx.resume();
    return ctx;
  }

  const hz = midi => 440 * Math.pow(2, (midi - 69) / 12);

  function tone(f, t0, d, { type = 'square', vol = .1, to = null, attack = .004 } = {}) {
    const o = ctx.createOscillator(), g = ctx.createGain();
    o.type = type;
    o.frequency.setValueAtTime(f, t0);
    if (to) o.frequency.exponentialRampToValueAtTime(to, t0 + d);
    g.gain.setValueAtTime(0, t0);
    g.gain.linearRampToValueAtTime(vol, t0 + attack);
    g.gain.exponentialRampToValueAtTime(.0001, t0 + d);
    o.connect(g).connect(master);
    o.start(t0);
    o.stop(t0 + d + .02);
  }

  let noiseBuf = null;
  function noise(t0, d, { vol = .15, filter = 'lowpass', freq = 1200, to = null, q = 1 } = {}) {
    if (!noiseBuf) {
      noiseBuf = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
      const data = noiseBuf.getChannelData(0);
      for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
    }
    const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
    s.buffer = noiseBuf;
    f.type = filter;
    f.Q.value = q;
    f.frequency.setValueAtTime(freq, t0);
    if (to) f.frequency.exponentialRampToValueAtTime(to, t0 + d);
    g.gain.setValueAtTime(vol, t0);
    g.gain.exponentialRampToValueAtTime(.0001, t0 + d);
    s.connect(f).connect(g).connect(master);
    s.start(t0);
    s.stop(t0 + d + .02);
  }

  /** an arpeggio: notes one after the other, the last one held */
  function seq(t, notes, step, opts = {}, hold = step * 3) {
    notes.forEach((n, i) => {
      const last = i === notes.length - 1;
      tone(hz(n), t + i * step, last ? hold : step * 1.1, opts);
      if (last) tone(hz(n - 12), t + i * step, hold, { ...opts, type: 'triangle', vol: (opts.vol || .1) * .9 });
    });
  }

  const SFX = {
    pop: t => tone(480, t, .08, { type: 'triangle', to: 1000, vol: .22 }),
    tick: t => tone(1800, t, .025, { vol: .035 }),
    key: t => noise(t, .022, { vol: .07, filter: 'highpass', freq: 3200 }),
    blip: t => tone(988, t, .09, { vol: .07 }),
    count: t => { tone(660, t, .14, { vol: .09 }); tone(330, t, .14, { type: 'triangle', vol: .12 }); },
    whoosh: t => noise(t, .32, { vol: .14, filter: 'bandpass', freq: 350, to: 2600, q: .9 }),
    stamp: t => { noise(t, .14, { vol: .4, freq: 800 }); tone(150, t, .2, { type: 'sine', to: 55, vol: .5 }); },
    error: t => { tone(110, t, .3, { type: 'sawtooth', vol: .07 }); tone(117, t, .3, { type: 'sawtooth', vol: .07 }); },
    chime: t => seq(t, [86, 93], .09, { type: 'triangle', vol: .16 }, .35),
    correct: t => seq(t, [72, 76, 79, 84], .07, { vol: .08 }, .4),
    oneup: t => seq(t, [76, 79, 83, 88], .075, { vol: .08 }, .35),
    levelup: t => seq(t, [60, 64, 67, 72, 76, 79, 84], .06, { vol: .08 }, .55),
    start: t => seq(t, [60, 64, 67, 72, 67, 72], .1, { vol: .08 }, .45),
    gameover: t => {
      [67, 64, 60, 55].forEach((n, i) => tone(hz(n), t + i * .2, .22, { vol: .1 }));
      tone(hz(43), t + .8, .7, { type: 'triangle', vol: .2, to: hz(38) });
    },
  };

  window.respawnSfx = {
    get on() { return on; },
    set(v) {
      on = v;
      if (v) ensure();
      try { localStorage.setItem('respawn-sound', v ? 'on' : 'off'); } catch { /* private mode */ }
    },
    play(name) {
      if (!on || !SFX[name]) return;
      const c = ensure();
      if (!c || c.state !== 'running') return;
      SFX[name](c.currentTime + .01);
    },
  };
})();
