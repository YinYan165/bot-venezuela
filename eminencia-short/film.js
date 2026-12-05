// THE FILM: "La eminencia". A list of shots (Shots.film); every frame is a pure function of t.
// The same slide, three venues, thirty years. Then the question nobody had asked.
(function () {
  const U = globalThis.U, G = globalThis.G, Ch = globalThis.Ch, Shots = globalThis.Shots, S = globalThis.SCORE, Studio = globalThis.Studio, Data = globalThis.Data;
  const { clamp, lerp, ease } = U;
  const { T, ev, clock, BEAT } = S;
  const W = G.W, H = G.H, SAFE = G.SAFE;
  const INK = '#221C1A';

  // ---------- the cast: one man, thirty years ----------
  const SKIN = '#D9A57A';
  const AGES = [
    { outfit: 'tee', shirt: '#E07A5F', hairStyle: 'quiff', hair: '#2A1E18', skin: SKIN, shoes: '#2A2A2A' }, // the student
    { outfit: 'shirt', shirt: '#BFD7EA', bottoms: 'pants', pants: '#4A4A55', hairStyle: 'short', hair: '#2A1E18', glasses: 'round', skin: SKIN, shoes: '#3A2A22' },
    { outfit: 'suit', robe: '#4A5A78', trim: '#C0392B', hairStyle: 'short', hair: '#9A9A9A', facialHair: 'mustache', glasses: 'square', build: 'broad', skin: SKIN, shoes: '#1E1E1E' },
    { outfit: 'suit', robe: '#2E2E3A', trim: '#F2B84B', hairStyle: 'bald', hair: '#ECECEC', facialHair: 'beard', glasses: 'bold', build: 'heavy', skin: SKIN, shoes: '#1E1E1E' },
  ];
  const ASKER = { outfit: 'hoodie', shirt: '#3FA89B', hairStyle: 'ponytail', hair: '#5A3A22', skin: '#B97D55', glasses: 'round' };
  globalThis.CAST = { joven: AGES[0], d1996: AGES[1], d2009: AGES[2], d2026: AGES[3], asker: ASKER };

  // ---------- helpers ----------
  const beatPh = (t) => clock.phase(t); // 0..1 within the beat
  const talking = (t) => (Math.floor((t - S.T(0)) / (BEAT / 2)) % 3 === 2 ? 'flat' : 'open');
  function fitText(ctx, str, maxW, size, fam, weight) {
    ctx.save(); let s = size;
    for (; s > 20; s -= 2) { ctx.font = G.font(s, fam, weight); if (ctx.measureText(str).width <= maxW) break; }
    ctx.restore(); return s;
  }
  // the caption card at the top of the safe area: a small kicker (year · venue) and the line
  function caption(ctx, t, line) {
    if (!line || !line.text) return;
    const a = clamp((t - line.t) / 0.18), pop = ease.outBack(a, 2.2);
    const cx = SAFE.x + SAFE.w / 2, cy = SAFE.y + 105;
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(-0.015); ctx.scale(pop, pop);
    const size = fitText(ctx, line.text, SAFE.w - 80, 74, 'Inter', 800);
    const hasK = !!line.kicker;
    const h = hasK ? 190 : 140;
    G.rrect(ctx, -SAFE.w / 2, -h / 2, SAFE.w, h, 18, { fill: '#FFF8E8', lw: 5, seed: 31 });
    if (hasK) G.text(ctx, line.kicker.toUpperCase(), 0, -h / 2 + 52, { size: 34, fam: 'Inter', weight: 800, align: 'center', color: '#C0392B', boil: 0 });
    G.text(ctx, line.text, 0, hasK ? 58 : 26, { size, fam: 'Inter', weight: 800, align: 'center', color: INK, boil: 0 });
    ctx.restore();
  }
  const lineAt = (t) => S.subtitles.filter((l) => t >= l.t && t < l.end).pop();

  // the one and only slide, with the deck's file name in the title bar
  function slide(ctx, x, y, w, h, file, t, { glow = 0 } = {}) {
    if (glow) { ctx.save(); ctx.shadowColor = `rgba(160,200,255,${glow})`; ctx.shadowBlur = 80; ctx.fillStyle = '#FFFFFF'; ctx.fillRect(x, y, w, h); ctx.restore(); }
    G.rrect(ctx, x, y, w, h, 10, { fill: '#FFFFFF', lw: 6, seed: 40 });
    G.rrect(ctx, x, y, w, 46, 8, { fill: '#3B5B92', lw: 4, seed: 41 });
    for (let k = 0; k < 3; k++) G.ellipse(ctx, x + 24 + k * 26, y + 23, 8, 8, { fill: ['#E0503E', '#F2B84B', '#4FB477'][k], lw: 2, seed: 42 + k });
    const fs = fitText(ctx, file, w - 120, 24, 'Inter', 700);
    G.text(ctx, file, x + w / 2 + 30, y + 31, { size: fs, fam: 'Inter', weight: 700, align: 'center', color: '#FFFFFF', boil: 0 });
    const sx = w / 640; // the slide's own units
    ctx.save(); ctx.translate(x, y + 46); ctx.scale(sx, sx);
    G.text(ctx, 'MI TEMA', 320, 92, { size: 78, fam: 'Bungee', weight: 400, align: 'center', color: '#3B5B92' });
    // the pie chart: it has always been this pie chart
    const pc = [170, 250], r = 95, parts = [[0, 0.62, '#E0503E'], [0.62, 0.86, '#F2B84B'], [0.86, 1, '#4FB477']];
    for (const [a0, a1, col] of parts) {
      ctx.beginPath(); ctx.moveTo(pc[0], pc[1]); ctx.arc(pc[0], pc[1], r, -Math.PI / 2 + a0 * Math.PI * 2, -Math.PI / 2 + a1 * Math.PI * 2); ctx.closePath();
      ctx.fillStyle = col; ctx.fill(); ctx.lineWidth = 4; ctx.strokeStyle = INK; ctx.stroke();
    }
    const bullets = ['• Lo mío', '• Lo de siempre', '• Lo que ya sabéis'];
    bullets.forEach((b, i) => G.text(ctx, b, 290, 200 + i * 58, { size: 34, fam: 'Inter', weight: 700, color: INK, boil: 0 }));
    G.text(ctx, 'Diapositiva 1 de 1', 620, 400, { size: 22, fam: 'Inter', weight: 400, align: 'right', color: '#888', boil: 0 });
    ctx.restore();
  }
  // a rubber stamp
  function stamp(ctx, text, x, y, t, t0, { size = 110, rot = -0.14, color = '#C0392B' } = {}) {
    const a = clamp((t - t0) / 0.14);
    if (a <= 0) return;
    const sc = lerp(2.4, 1, ease.outCubic(a));
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(sc, sc); ctx.globalAlpha = 0.25 + 0.75 * a;
    ctx.font = G.font(size, 'Bungee', 400); const w = ctx.measureText(text).width + size * 0.6;
    ctx.strokeStyle = color; ctx.lineWidth = size * 0.09; ctx.strokeRect(-w / 2, -size * 0.75, w, size * 1.2);
    G.text(ctx, text, 0, size * 0.32, { size, fam: 'Bungee', weight: 400, align: 'center', color, boil: 0.4 });
    ctx.restore();
  }
  function lectern(ctx, x, y, s, label) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.poly(ctx, [[-130, -330], [130, -330], [105, 0], [-105, 0]], { fill: '#8E6444', lw: 5, seed: 60, step: 30 });
    G.rrect(ctx, -150, -360, 300, 40, 6, { fill: '#6E4A30', lw: 5, seed: 61 });
    G.line(ctx, [[60, -360], [100, -440]], { color: '#2A2A2A', lw: 6, seed: 62 }); // the microphone
    G.ellipse(ctx, 104, -450, 14, 18, { fill: '#3A3A3A', lw: 3, seed: 63 });
    G.ellipse(ctx, 0, -200, 62, 62, { fill: '#F2D08A', lw: 4, seed: 64 });
    G.text(ctx, label, 0, -186, { size: 40, fam: 'Bungee', weight: 400, align: 'center', color: '#6E4A30' });
    ctx.restore();
  }
  // the audience from behind: n heads in rows, bouncing in big rooms
  function crowd(ctx, t, n, energy, { frozen = false } = {}) {
    const rows = n <= 3 ? 1 : n < 40 ? 3 : 5;
    const per = Math.ceil(n / rows);
    const tt = frozen ? ev.scratch - 0.01 : t;
    for (let r = 0; r < rows; r++) {
      const y = 1560 + r * (rows > 3 ? 85 : 120);
      const sc = 1 + r * 0.18;
      for (let i = 0; i < per; i++) {
        const k = r * per + i;
        const x = (i + 0.5 + (r % 2) * 0.5) * (W + 120) / per - 60 + (G.rnd(k, 3) - 0.5) * 30;
        const bob = energy >= 1 ? Math.max(0, Math.sin(Math.PI * clock.phase(tt + G.rnd(k, 7) * 0.08))) * (energy === 2 ? 26 : 8) : 0;
        const hy = y - bob;
        const shirt = ['#3B5B92', '#E07A5F', '#4FB477', '#8E6444', '#6B4E8A', '#F2B84B', '#3A3A44'][Math.floor(G.rnd(k, 1) * 7)];
        const hair = ['#2A1E18', '#5A3A22', '#9A9A9A', '#1E1A1A', '#B8742A'][Math.floor(G.rnd(k, 2) * 5)];
        if (energy === 2 && G.rnd(k, 4) < 0.4) { // arms up, some with phones filming
          const side = G.rnd(k, 5) < 0.5 ? -1 : 1, ax = x + side * 40 * sc, ay = hy - 150 * sc - bob * 0.5;
          G.line(ctx, [[x + side * 30 * sc, hy + 20 * sc], [ax, ay]], { color: SKIN, lw: 16 * sc, seed: 800 + k });
          if (G.rnd(k, 6) < 0.5) { G.rrect(ctx, ax - 16 * sc, ay - 52 * sc, 32 * sc, 54 * sc, 6, { fill: '#1E1E28', lw: 3, seed: 900 + k }); ctx.save(); ctx.fillStyle = 'rgba(200,230,255,0.9)'; ctx.fillRect(ax - 11 * sc, ay - 46 * sc, 22 * sc, 40 * sc); ctx.restore(); }
        }
        G.rrect(ctx, x - 60 * sc, hy + 30 * sc, 120 * sc, 140 * sc, 40 * sc, { fill: shirt, lw: 4, seed: 700 + k });
        G.ellipse(ctx, x, hy, 44 * sc, 52 * sc, { fill: G.rnd(k, 8) < 0.15 ? SKIN : hair, lw: 4, seed: 600 + k });
      }
    }
  }
  // the tiny room of 1996: three chairs, two people, one asleep
  function tinyAudience(ctx, t) {
    const chair = (x) => { G.rrect(ctx, x - 70, 1640, 140, 150, 10, { fill: '#B7A48A', lw: 4, seed: 1000 + x }); G.rrect(ctx, x - 80, 1760, 160, 30, 6, { fill: '#9C8A70', lw: 4, seed: 1001 + x }); };
    for (const x of [200, 540, 880]) chair(x);
    const head = (x, col, tilt) => { G.rrect(ctx, x - 62, 1680, 124, 160, 40, { fill: col, lw: 4, seed: 1100 + x }); ctx.save(); ctx.translate(x, 1640); ctx.rotate(tilt); G.ellipse(ctx, 0, 0, 46, 54, { fill: '#5A3A22', lw: 4, seed: 1200 + x }); ctx.restore(); };
    head(200, '#6B4E8A', 0);
    head(880, '#4FB477', 0.45 + 0.04 * Math.sin(t * 2));
    for (let k = 0; k < 3; k++) { const a = ((t * 0.7 + k / 3) % 1); ctx.save(); ctx.globalAlpha = 1 - a; G.text(ctx, 'z', 930 + a * 60, 1560 - a * 140 - k * 10, { size: 40 + k * 10, fam: 'Caveat', color: '#3B5B92' }); ctx.restore(); }
  }

  // ---------- 1. the hook: the student finds HIS topic ----------
  function hook(ctx, t) {
    ctx.fillStyle = '#F4E9D4'; ctx.fillRect(0, 0, W, H);
    G.hatch(ctx, [0, 0, W, H], { color: 'rgba(120,80,40,0.07)', gap: 16 });
    // a bookshelf behind
    for (let r = 0; r < 3; r++) {
      G.rrect(ctx, 80, 560 + r * 190, 920, 18, 3, { fill: '#8E6444', lw: 4, seed: 200 + r });
      for (let b = 0; b < 14; b++) {
        const h = 110 + G.rnd(b, r) * 50, w = 40 + G.rnd(r, b) * 20;
        G.rrect(ctx, 100 + b * 64, 560 + r * 190 - h, w, h, 3, { fill: ['#C0392B', '#3B5B92', '#4FB477', '#F2B84B', '#6B4E8A'][(b + r) % 5], lw: 3, seed: 210 + b + r * 20 });
      }
    }
    const lit = t >= ev.idea;
    if (lit) G.rays(ctx, 540, 840, { n: 30, r0: 140, r1: 1400, color: 'rgba(242,184,75,0.55)', lw: 18, seed: 3, spin: (t - ev.idea) * 0.4 });
    // the desk
    G.rrect(ctx, 60, 1440, 960, 60, 8, { fill: '#8E6444', lw: 5, seed: 230 });
    G.rrect(ctx, 120, 1500, 40, 300, 6, { fill: '#6E4A30', lw: 4, seed: 231 }); G.rrect(ctx, 920, 1500, 40, 300, 6, { fill: '#6E4A30', lw: 4, seed: 232 });
    // the student, reading, then looking up
    const look = lit ? 0 : 0.0;
    Ch.person(ctx, { x: 540, y: 1700, s: 1.55, pose: 'stand', style: AGES[0], handL: [-110, -250], handR: [110, -250], eyes: lit ? 'happy' : 'normal', lookY: lit ? -0.6 : 0.8, look, brows: lit ? 'up' : 'neutral', mouth: lit ? 'grin' : 'flat', seed: 300 });
    // the big book, open on the desk
    ctx.save(); ctx.translate(540, 1330); ctx.rotate(-0.04);
    G.poly(ctx, [[-260, -20], [0, 10], [0, 170], [-250, 140]], { fill: '#FFF8E8', lw: 5, seed: 320, step: 30 });
    G.poly(ctx, [[260, -20], [0, 10], [0, 170], [250, 140]], { fill: '#FFF8E8', lw: 5, seed: 321, step: 30 });
    for (let k = 0; k < 4; k++) { G.line(ctx, [[-220, 30 + k * 28], [-40, 46 + k * 28]], { color: '#B0A898', lw: 4, seed: 330 + k }); G.line(ctx, [[40, 46 + k * 28], [220, 30 + k * 28]], { color: '#B0A898', lw: 4, seed: 340 + k }); }
    ctx.restore();
    G.rrect(ctx, 300, 1450, 480, 60, 8, { fill: '#C0392B', lw: 5, seed: 350 });
    G.text(ctx, 'MI TEMA', 540, 1496, { size: 46, fam: 'Bungee', weight: 400, align: 'center', color: '#FFF8E8' });
    // the lightbulb
    if (lit) {
      const p = lerp(0.7, 1, ease.outBack(clamp((t - ev.idea) / 0.2), 3));
      ctx.save(); ctx.translate(540, 700); ctx.scale(p, p);
      G.ellipse(ctx, 0, 0, 85, 95, { fill: '#FFE27A', lw: 6, seed: 360 });
      G.rrect(ctx, -40, 80, 80, 60, 8, { fill: '#9A9A9A', lw: 5, seed: 361 });
      G.line(ctx, [[-25, 20], [0, -20], [25, 20]], { color: '#C98A20', lw: 6, seed: 362 });
      ctx.restore();
      const fl = 1 - clamp((t - ev.idea) / 0.12);
      if (fl > 0) { ctx.save(); ctx.fillStyle = `rgba(255,250,225,${0.85 * fl})`; ctx.fillRect(-200, -200, W + 400, H + 400); ctx.restore(); }
    }
  }

  // ---------- 2. the talks ----------
  function talk(i) {
    return (ctx, t) => {
      const tk = S.talks[i], age = AGES[i + 1];
      // the room
      if (i === 0) { ctx.fillStyle = '#E8DCC3'; ctx.fillRect(0, 0, W, H); for (let k = 0; k < 12; k++) G.line(ctx, [[k * 95, 1050], [k * 95, 1500]], { color: 'rgba(110,74,48,0.35)', lw: 4, seed: 400 + k }); G.rrect(ctx, -10, 1040, W + 20, 20, 3, { fill: '#8E6444', lw: 4, seed: 420 }); }
      if (i === 1) { const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#2F4F6F'); g.addColorStop(1, '#1B2E44'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); G.rrect(ctx, 40, 1280, 1000, 40, 6, { fill: '#5C3A2A', lw: 4, seed: 430 }); }
      if (i === 2) {
        ctx.fillStyle = '#120F1C'; ctx.fillRect(0, 0, W, H);
        // lasers sweeping on the beat
        for (let k = 0; k < 8; k++) {
          const side = k % 2 ? 1 : -1, ox = side > 0 ? W + 40 : -40, ang = Math.PI / 2 + side * (0.4 + 0.35 * Math.sin(t * 2.2 + k));
          ctx.save(); ctx.globalAlpha = 0.35 + 0.35 * (1 - beatPh(t)); ctx.strokeStyle = ['#FF4FD8', '#4FE3FF', '#F2E94B', '#7CFF6B'][k % 4]; ctx.lineWidth = 6;
          ctx.beginPath(); ctx.moveTo(ox, 140); ctx.lineTo(ox + Math.cos(ang) * 2400 * -side, 140 + Math.sin(ang) * 2400); ctx.stroke(); ctx.restore();
        }
        G.rays(ctx, 630, 760, { n: 24, r0: 380, r1: 1500, color: 'rgba(120,160,255,0.18)', lw: 22, seed: 5, spin: t * 0.2 });
      }
      // the screen and the slide
      const sw = i === 2 ? 720 : 620, sh = sw * 0.72, sx = 630 - sw / 2, sy = 520 - (i === 2 ? 30 : 0);
      if (i > 0) G.rrect(ctx, sx - 18, sy - 18, sw + 36, sh + 36, 8, { fill: '#2A2A2A', lw: 5, seed: 450 });
      slide(ctx, sx, sy, sw, sh, tk.file, t, { glow: i === 2 ? 0.8 : 0 });
      stamp(ctx, tk.year, sx + sw - 120, sy + sh - 40, t, tk.t + BEAT * 2, { size: 64 });
      // the speaker at his lectern, pointing at the slide
      const sp = i === 2 ? 1.55 : 1.45;
      const ph = Math.sin(clock.beatPos(t) * Math.PI) * 0.03;
      Ch.person(ctx, { x: 240, y: 1600, s: sp, pose: 'stand', style: age, gesture: 'point', look: 0.6, mouth: talking(t), eyes: i === 2 ? 'happy' : 'normal', brows: i === 0 ? 'neutral' : 'up', headRot: ph, seed: 500 + i * 10 });
      lectern(ctx, 240, 1600, sp * 0.72, i === 2 ? 'DR.' : 'Yo');
      // the audience
      if (i === 0) tinyAudience(ctx, t); else crowd(ctx, t, tk.crowd, tk.energy);
      if (i === 2) G.confetti(ctx, t, ev.talk3, { n: 120, seed: 7 });
    };
  }

  // ---------- 3. "¿y de otro tema?" (frozen, the camera turns to the crowd) ----------
  function question(ctx, t) {
    ctx.fillStyle = '#1A1726'; ctx.fillRect(0, 0, W, H);
    // a wall of faces looking at the stage, frozen; their eyes swing to her on the bubble
    const QV = S.vo.find((v) => v.id === 'q');
    const turn = clamp((t - QV.at) / 0.15);
    for (let r = 0; r < 6; r++) for (let i = 0; i < 9; i++) {
      const k = r * 9 + i, x = 60 + i * 125 + (r % 2) * 60, y = 760 + r * 150;
      if (Math.abs(x - 540) < 130 && y > 1000 && y < 1500) continue; // room for her
      const sc = 0.8 + r * 0.06;
      G.rrect(ctx, x - 55 * sc, y + 40 * sc, 110 * sc, 140 * sc, 36 * sc, { fill: ['#3B5B92', '#E07A5F', '#4FB477', '#6B4E8A', '#3A3A44'][k % 5], lw: 3, seed: 1300 + k });
      G.ellipse(ctx, x, y, 44 * sc, 50 * sc, { fill: ['#D9A57A', '#B97D55', '#8D5A3B', '#E8BE98'][k % 4], lw: 3, seed: 1400 + k });
      G.ellipse(ctx, x, y - 34 * sc, 46 * sc, 22 * sc, { fill: ['#2A1E18', '#5A3A22', '#9A9A9A', '#1E1A1A'][k % 4], lw: 3, seed: 1500 + k });
      const dx = Math.sign(540 - x) * 7 * turn * sc;
      for (const ex of [-14, 14]) G.ellipse(ctx, x + ex * sc + dx, y + 4, 5, 6, { fill: INK, lw: 0, seed: 1600 + k });
    }
    ctx.save(); ctx.fillStyle = 'rgba(10,8,20,0.35)'; ctx.fillRect(0, 0, W, H); ctx.restore();
    // a spotlight on her
    ctx.save(); const g = ctx.createRadialGradient(540, 1250, 40, 540, 1250, 520); g.addColorStop(0, 'rgba(255,240,200,0.45)'); g.addColorStop(1, 'rgba(255,240,200,0)'); ctx.fillStyle = g; ctx.fillRect(0, 600, W, 1300); ctx.restore();
    const talkingNow = t >= QV.at && t < QV.at + QV.dur;
    Ch.person(ctx, { x: 540, y: 1720, s: 1.35, pose: 'stand', style: ASKER, gesture: 'pointUp', mouth: talkingNow ? talking(t) : 'flat', brows: 'up', eyes: 'normal', seed: 1700 });
    // the speech bubble
    if (t >= QV.at) {
      const p = ease.outBack(clamp((t - QV.at) / 0.18), 2.5);
      ctx.save(); ctx.translate(540, 470); ctx.scale(p, p);
      G.rrect(ctx, -400, -150, 800, 300, 60, { fill: '#FFFFFF', lw: 6, seed: 1800 });
      G.poly(ctx, [[-40, 140], [40, 140], [10, 260]], { fill: '#FFFFFF', lw: 6, seed: 1801, step: 30 });
      ctx.fillStyle = '#FFFFFF'; ctx.fillRect(-36, 128, 72, 20);
      G.text(ctx, 'Perdone, doctor…', 0, -40, { size: 54, fam: 'Inter', weight: 700, align: 'center', color: '#555', boil: 0 });
      G.text(ctx, '¿y de OTRO tema?', 0, 70, { size: 84, fam: 'Inter', weight: 800, align: 'center', color: INK, boil: 0 });
      ctx.restore();
    }
    // the record-scratch freeze tag
    const f = clamp((t - ev.scratch) / 0.1);
    G.decor(() => { ctx.save(); ctx.globalAlpha = f; G.text(ctx, '* silencio *', 540, 1880, { size: 44, fam: 'Caveat', align: 'center', color: '#B8B0C8' }); ctx.restore(); });
  }

  // ---------- 4. the stare ----------
  function stare(ctx, t) {
    const a = t - ev.stare;
    ctx.fillStyle = '#0E0C16'; ctx.fillRect(0, 0, W, H);
    ctx.save(); const g = ctx.createRadialGradient(540, 1100, 60, 540, 1100, 800); g.addColorStop(0, 'rgba(255,240,200,0.5)'); g.addColorStop(1, 'rgba(255,240,200,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore();
    const DV = S.vo.find((v) => v.id === 'd'), dTalk = t >= DV.at && t < DV.at + DV.dur;
    Ch.person(ctx, { x: 540, y: 2650, s: 3.3, pose: 'stand', style: AGES[3], eyes: 'wide', mouth: dTalk ? talking(t) : 'o', brows: 'worried', sweat: clamp(a / 0.6), look: 0.15 * Math.sin(a * 9), seed: 530 });
    // a single tick-tock in the silence
    for (let b = 99; b < 4; b++) { const tb = T(9, b); if (t >= tb) { ctx.save(); ctx.globalAlpha = clamp(1 - (t - tb) / 0.5); G.text(ctx, b % 2 ? 'tic…' : 'tac…', b % 2 ? 180 : 820, 1440, { size: 60, fam: 'Caveat', align: 'center', color: '#B8B0C8' }); ctx.restore(); } }
  }

  // ---------- 5. the coronation ----------
  function crown(ctx, t) {
    const a = t - ev.crown;
    const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#5B1E6B'); g.addColorStop(1, '#C0392B'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    G.rays(ctx, 540, 1000, { n: 34, r0: 160, r1: 1700, color: 'rgba(242,184,75,0.5)', lw: 22, seed: 9, spin: a * 0.3 });
    // the podium: number 1, and the self-citation counter
    G.rrect(ctx, 240, 1400, 600, 540, 12, { fill: '#F2B84B', lw: 6, seed: 1900, hatch: { color: 'rgba(120,80,20,0.15)', gap: 12 } });
    G.text(ctx, '1', 540, 1530, { size: 120, fam: 'Bungee', weight: 400, align: 'center', color: '#8A5A12' });
    // the red cape, behind him
    const wave = Math.sin(t * 6) * 18;
    G.poly(ctx, [[470, 1060], [610, 1060], [700 + wave, 1395], [380 - wave, 1395]], { fill: '#B3202E', lw: 5, seed: 1910, step: 40 });
    const sc = 1.2;
    Ch.person(ctx, { x: 540, y: 1400, s: sc, pose: 'stand', style: AGES[3], handL: [-150, -480 + Math.sin(t * 8) * 6], handR: [150, -470], eyes: 'happy', mouth: 'grin', brows: 'up', blush: 0.5, seed: 540 });
    // the trophy in his raised hand: "A MÍ MISMO"
    ctx.save(); ctx.translate(540 + 150 * sc, 1400 - 470 * sc - 30); ctx.rotate(0.12);
    G.poly(ctx, [[-50, -110], [50, -110], [30, -20], [-30, -20]], { fill: '#F2D04B', lw: 5, seed: 1920, step: 20 });
    G.rrect(ctx, -10, -24, 20, 40, 4, { fill: '#F2D04B', lw: 4, seed: 1921 });
    G.rrect(ctx, -40, 10, 80, 26, 4, { fill: '#6E4A30', lw: 4, seed: 1922 });
    ctx.restore();
    // the laurel wreath on his own head (he put it there himself)
    const hx = 540, hy = 1400 - 390 * sc;
    for (const side of [-1, 1]) for (let k = 0; k < 7; k++) {
      const ang = Math.PI * (0.15 + k * 0.1), lx = hx + side * Math.cos(ang) * 115, ly = hy - 20 - Math.sin(ang) * 75 + k * 4;
      ctx.save(); ctx.translate(lx, ly); ctx.rotate(side * (ang - Math.PI / 2)); G.ellipse(ctx, 0, 0, 13, 28, { fill: '#4FB477', lw: 3, seed: 1930 + k + side * 10 }); ctx.restore();
    }
    // the self-citation counter on the podium
    ctx.save(); ctx.translate(195, 1215); ctx.rotate(-0.06);
    G.rrect(ctx, -130, -95, 260, 190, 16, { fill: '#FFF8E8', lw: 5, seed: 1940 });
    G.text(ctx, 'AUTOCITAS', 0, -40, { size: 32, fam: 'Inter', weight: 800, align: 'center', color: '#C0392B', boil: 0 });
    Data.counter(ctx, { x: 0, y: 55, from: 0, to: 4312, t, t0: ev.crown + 0.2, t1: ev.end - 0.3, size: 76, color: '#5B1E6B', sep: '.' });
    ctx.restore();
    // the stamp
    stamp(ctx, 'EMINENCIA', 500, 560, t, ev.crown, { size: 104, rot: -0.12, color: '#FFF8E8' });
    G.confetti(ctx, t, ev.crown, { n: 160, seed: 12 });
  }

  // ---------- 6. the end card ----------
  function endCard(ctx, t) {
    ctx.fillStyle = '#16131F'; ctx.fillRect(0, 0, W, H);
    const P = S.endPops;
    const lines = [[P[0], 'MISMO TEMA.', '#F2B84B'], [P[1], 'MISMA DIAPO.', '#F2B84B'], [P[2], '30 AÑOS.', '#E0503E']];
    lines.forEach(([t0, s, col], k) => {
      const p = ease.outBack(clamp((t - t0) / 0.2), 2.6);
      if (p <= 0) return;
      ctx.save(); ctx.translate(SAFE.x + SAFE.w / 2, 560 + k * 190); ctx.rotate(-0.03 + k * 0.025); ctx.scale(p, p);
      const size = fitText(ctx, s, SAFE.w - 20, 120, 'Bungee', 400);
      G.text(ctx, s, 0, 0, { size, fam: 'Bungee', weight: 400, align: 'center', color: col, stroke: INK, strokeW: 10 });
      ctx.restore();
    });
    // the little slide icon, the same slide, tiny
    if (t >= P[2]) { ctx.save(); ctx.globalAlpha = clamp((t - P[2]) / 0.3); slide(ctx, SAFE.x + SAFE.w / 2 - 200, 1060, 400, 288, 'mi_tema_v88.ppt', t); ctx.restore(); }
    const q = clamp((t - S.vo.find((v) => v.id === 'n7').at) / 0.3);
    if (q > 0) { ctx.save(); ctx.globalAlpha = q; G.text(ctx, '¿A quién te recuerda?', SAFE.x + SAFE.w / 2, 1450, { size: 72, fam: 'Caveat', align: 'center', color: '#FFF8E8' }); ctx.restore(); }
  }

  const film = Shots.film([
    { at: 0, draw: hook, cam: Shots.push(1.0, 1.06) },
    { at: ev.talk1, draw: talk(0), in: 'cut', cam: Shots.push(1, 1.04) },
    { at: ev.talk2, draw: talk(1), in: 'cut', cam: Shots.push(1.02, 1.07) },
    { at: ev.talk3, draw: talk(2), in: 'flash', cam: Shots.combine(Shots.shake(22, ev.talk3, 5), Shots.push(1, 1.06)) },
    { at: ev.scratch, draw: question, in: 'cut', cam: Shots.push(1, 1.05) },
    { at: ev.stare, draw: stare, in: 'cut', cam: Shots.push(1, 1.12) },
    { at: ev.crown, draw: crown, in: 'flash', cam: Shots.shake(18, ev.crown, 5) },
    { at: ev.end, draw: endCard, in: 'cut' },
  ]);

  Studio.film({
    post: { vignette: 0.25, grain: 0.04, paper: 0.35 },
    fadeOut: 0.6,
    draw(ctx, t) {
      film(ctx, t);
      if (t < ev.end) caption(ctx, t, lineAt(t));
    },
  });
})();
