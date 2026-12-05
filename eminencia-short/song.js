// THE SONG: every sound comes from an event in score.js.   node song.js   (STEMS=1 writes stems, LUFS=-14 sets loudness)
// The same "ta-ta-ta-TAN" jingle on every slide click, each time on a bigger instrument (marimba → brass →
// supersaw), a record scratch, an awkward ticking silence, then a self-coronation fanfare.
const path = require('path');
const { SR, Bus, reverb } = require('./engine/audio/dsp');
const I = require('./engine/audio/instruments');
const MIX = require('./engine/audio/mix');
const Genre = require('./engine/audio/genres');
const U = require('./engine/util');
const sc = require('./score');
const { T, BEAT, DURATION, m, ev, clock, chordAt } = sc;

const N = Math.ceil(DURATION * SR);
const bus = () => new Bus(N);
const drums = bus(), bass = bus(), pad = bus(), keys = bus(), lead = bus(), brass = bus(), crowd = bus(), fx = bus(), verb = bus();
const rng = U.mulberry32(11);

// ---------- the hook: a sleepy lofi start, a lightbulb ----------
Genre.play('lofi', { clock, from: 0, to: 2, chordAt, buses: { drums, bass, pad, keys }, gain: 0.55 });
fx.addMono(I.pop(1800), ev.idea, 0.45);
fx.addMono(I.bell(2093, 0.5), ev.idea, 0.28);
verb.addMono(I.bell(2093, 0.5), ev.idea, 0.15);

// ---------- the three talks ----------
const playJingle = (notes, kind, g) => {
  for (const n of notes) {
    if (kind === 'marimba') { lead.addMono(I.marimba(n.midi), n.t, g); verb.addMono(I.marimba(n.midi), n.t, g * 0.3); }
    if (kind === 'brass') { const { L, R } = I.brassNote(n.midi - 12, n.dur, { bright: 1.2, seed: n.midi, stab: n.dur < BEAT }); brass.addStereo(L, R, n.t, g); }
    if (kind === 'saw') { const { L, R } = I.supersaw(n.midi, n.dur, { cutoff: 6000, seed: n.midi }); lead.addStereo(L, R, n.t, g); }
    if (kind === 'box') { lead.addMono(I.musicBox(n.midi), n.t, g); verb.addMono(I.musicBox(n.midi), n.t, g * 0.5); }
  }
};
const claps = (t0, t1, n, g, seed) => { const r = U.mulberry32(seed); for (let i = 0; i < n; i++) crowd.addMono(I.clap({ seed: seed + i, spread: 0.004 }), t0 + r() * (t1 - t0), g * (0.6 + r() * 0.4), (r() - 0.5) * 1.6); };

// talk 1: a tiny room. Marimba jingle, a soft kit, three polite claps.
fx.addMono(I.tvClick(), ev.talk1, 0.6);
Genre.play('lofi', { clock, from: 2, to: 4, chordAt, buses: { drums, bass, pad, keys }, gain: 0.7 });
playJingle(sc.hooks[0], 'marimba', 0.55);
claps(T(3, 2), T(3, 3.5), 3, 0.25, 100);

// talk 2: a national congress. Boom-bap, the jingle doubled on brass, real applause.
fx.addMono(I.tvClick(), ev.talk2, 0.6);
drums.addMono(I.crash(2), ev.talk2, 0.3);
Genre.play('boombap', { clock, from: 4, to: 6, chordAt, buses: { drums, bass, pad, keys }, gain: 0.9 });
playJingle(sc.hooks[1], 'marimba', 0.5);
playJingle(sc.hooks[1], 'brass', 0.22);
claps(T(5, 1.5), T(5, 3.8), 26, 0.16, 200);

// talk 3: the WORLD congress. EDM drop, supersaw + brass jingle, a stadium.
fx.addMono(I.tvClick(), ev.talk3, 0.6);
drums.addMono(I.crash(3), ev.talk3, 0.55);
fx.addMono(I.subBoom(1.4, 80, 34), ev.talk3, 0.55);
const edm = Genre.play('edm', { clock, from: 6, to: 8, chordAt, buses: { drums, bass, pad, keys }, gain: 1 });
playJingle(sc.hooks[2], 'saw', 0.32);
playJingle(sc.hooks[2], 'brass', 0.3);
claps(T(6, 2), T(7, 3.6), 120, 0.1, 300);
for (let i = 0; i < 30; i++) {
  const t = T(6, 1.8) + rng() * (T(7, 3.4) - T(6, 1.8));
  crowd.addMono(I.voice(m('A4') + Math.floor(rng() * 8), 0.3 + rng() * 0.3, { syl: rng() < 0.5 ? 'o' : 'e', type: rng() < 0.5 ? 'tenor' : 'alto', seed: 70 + i, glide: 2 + rng() * 3, breath: 0.2, shout: 1.3 }), t, 0.05, (rng() - 0.5) * 1.4);
}

// ---------- "¿y de otro tema?": scratch, silence, a lonely cough-tick ----------
fx.addMono(I.scratch(0.34), ev.scratch, 0.55);
fx.addMono(I.thud(140, 0.08), ev.scratch, 0.5);
fx.addMono(I.pop(900), sc.vo.find((v) => v.id === 'q').at, 0.2); // the speech bubble
fx.addMono(I.bwomp(), ev.stare, 0.45);
for (let b = 99; b < 4; b++) fx.addMono(I.woodTick(b % 2 ? 1.2 : 1), T(9, b), 0.14, b % 2 ? 0.3 : -0.3); // a clock in the silence

// ---------- the coronation: timpani, a fanfare, a choir ----------
drums.addMono(I.crash(4), ev.crown, 0.55);
drums.addMono(I.timpani(m('C2')), ev.crown, 0.7);
fx.addMono(I.subBoom(1.6, 70, 30), ev.crown, 0.5);
Genre.play('orchestral', { clock, from: 10, to: 12, chordAt, buses: { drums, bass, pad, keys }, gain: 0.9 });
// "ta-ta-TAAAN" brass on each chord: Ab - Bb - C
for (const [bar, beats] of [[10, [0, 0.5, 1]], [11, [0, 0.5, 1]]]) {
  const c = sc.chords.find((q) => q.bar === bar);
  beats.forEach((beat, i) => { for (const n of c.notes) { const d = i === 2 ? BEAT * 2.6 : BEAT * 0.4; const { L, R } = I.brassNote(n, d, { bright: 1.3, seed: n + bar + i, stab: i < 2 }); brass.addStereo(L, R, T(bar, beat), 0.14); } });
}
for (const n of ['C4', 'E4', 'G4', 'C5']) { const { L, R } = I.brassNote(m(n), BEAT * 6, { bright: 1.2, seed: m(n) }); brass.addStereo(L, R, T(12), 0.08); }
// a choir "aaah" under the crown
for (const [bar, name] of [[10, 'Ab'], [11, 'Bb'], [12, 'C']]) {
  const c = sc.chords.find((q) => q.bar === bar && q.name === name);
  c.notes.forEach((n, k) => { const v = I.voice(n, bar === 12 ? BEAT * 6 : BEAT * 3.8, { syl: 'a', type: k ? 'alto' : 'tenor', seed: bar * 7 + k, vib: 0.25, breath: 0.1 }); pad.addMono(v, T(bar), 0.06, (k - 1) * 0.4); verb.addMono(v, T(bar), 0.05); });
}
drums.addMono(I.timpani(m('C2')), T(12), 0.6);
drums.addMono(I.crash(5), T(12), 0.35);
// the end card: the jingle one last time, tiny, on a music box
playJingle(sc.hooks[0].map((n) => ({ ...n, t: n.t + T(12, 2) - T(2) })), 'box', 0.28);

// ---------- the voiceover (cloned AI narrator, lines in voice/*.wav, placed by score.js) ----------
const voice = bus();
for (const ln of sc.vo || []) { const b = MIX.loadAudio(path.join(__dirname, 'voice', ln.id + '.wav')); voice.addStereo(b.L, b.R, ln.at, ln.gain || 1); }

// ---------- mix ----------
const room = reverb(verb, { room: 0.7, damp: 0.4 });
const music = [drums, bass, pad, keys, lead, brass, crowd];
for (const b of music) MIX.gate(b, ev.scratch - BEAT * 0.5, ev.crown - 0.01, 0.01); // an 8th of held breath, then the scratch // the silence after the scratch
MIX.sidechain([pad, bass], edm.kicks, { depth: 0.45 });
MIX.duck(music, voice, { depth: 0.72 });
const stems = { drums, bass, pad, keys, lead, brass, crowd, fx, voice, verb: room };
const GAIN = { drums: 1, bass: 0.8, pad: 1, keys: 1, lead: 1.4, brass: 1.8, crowd: 1.6, fx: 1, voice: 2.0, verb: 0.5 };
const mix = MIX.mixdown(stems, GAIN, { stemDir: process.env.STEMS ? path.join(__dirname, 'out') : null });
MIX.highpass(mix, 28);
MIX.fadeOut(mix, DURATION - 0.8, DURATION);
const res = MIX.master(mix, 0.8, undefined, { lufs: process.env.LUFS ? +process.env.LUFS : -14 });
MIX.writeWav(path.join(__dirname, 'out', 'music.wav'), mix);
console.log(`out/music.wav  ${DURATION.toFixed(1)}s  ${res.lufs.toFixed(1)} LUFS`);
