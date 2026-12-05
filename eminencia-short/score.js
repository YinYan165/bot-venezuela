// LA EMINENCIA (9:16, ~27s): te aprendes un tema y te pasas la carrera entera contándolo.
// Comic escalation: the same talk, the same single slide, three times, each venue bigger and the
// speaker older, the same four-note "ta-ta-ta-TAN" jingle each time louder. Then a record scratch:
// "¿y de otro tema?". Silence. Then the self-coronation as EMINENCIA. All characters are made up.
(function () {
  const node = typeof require !== 'undefined';
  const U = node ? require('./engine/util') : globalThis.U;
  const MU = node ? require('./engine/music') : globalThis.MUSIC;
  const { m, makeClock, makeChords } = MU;

  const FPS = 30;
  const FORMAT = '9:16';
  const [W, H] = U.formatSize(FORMAT);
  const SAFE = U.safeArea(W, H);
  const clock = makeClock({ bpm: 128, offset: 0.3 });
  const { T, BEAT } = clock;
  const DURATION = T(14) + 1.4;

  const ev = {
    idea: T(1), // the lightbulb: he has found HIS topic
    talk1: T(2), talk2: T(4), talk3: T(6), // slide click → each talk
    scratch: T(8), // "¿y de otro tema?"
    stare: T(9), // the blank stare (bwomp)
    crown: T(10), // EMINENCIA stamp
    end: T(12),
  };
  const S = { hook: [0, T(2)], talk1: [T(2), T(4)], talk2: [T(4), T(6)], talk3: [T(6), T(8)], question: [T(8), T(9)], stare: [T(9), T(10)], crown: [T(10), T(12)], end: [T(12), DURATION] };

  // the three talks: year, venue, the file name of the (same) slide deck, how big the crowd is
  const talks = [
    { t: ev.talk1, year: '1996', venue: 'Jornadas de la comarca', file: 'mi_tema.ppt', crowd: 3, energy: 0 },
    { t: ev.talk2, year: '2009', venue: 'Congreso Nacional', file: 'mi_tema_v12_final.ppt', crowd: 22, energy: 1 },
    { t: ev.talk3, year: '2026', venue: 'Congreso MUNDIAL', file: 'mi_tema_v87_FINAL_def(2).ppt', crowd: 90, energy: 2 },
  ];

  // the gag jingle: "ta-ta-ta-TAN" on every slide click (bar start), answered on beat 2
  const jingle = (bar) => [
    { t: T(bar, 0), dur: BEAT * 0.45, midi: m('C5') }, { t: T(bar, 0.5), dur: BEAT * 0.45, midi: m('E5') },
    { t: T(bar, 1), dur: BEAT * 0.45, midi: m('G5') }, { t: T(bar, 1.5), dur: BEAT * 1.4, midi: m('C6') },
  ];
  const hooks = [2, 4, 6].map((b) => jingle(b));

  const { chords, chordAt } = makeChords(clock, {
    C: { notes: ['E4', 'G4', 'C5'], bass: 'C2' }, Am: { notes: ['E4', 'A4', 'C5'], bass: 'A1' }, F: { notes: ['F4', 'A4', 'C5'], bass: 'F2' }, G: { notes: ['D4', 'G4', 'B4'], bass: 'G2' },
    Ab: { notes: ['Eb4', 'Ab4', 'C5'], bass: 'Ab1' }, Bb: { notes: ['F4', 'Bb4', 'D5'], bass: 'Bb1' },
  }, [
    [0, 0, 4, 'Am'], [1, 0, 4, 'G'], [2, 0, 4, 'C'], [3, 0, 4, 'G'], [4, 0, 4, 'C'], [5, 0, 4, 'G'], [6, 0, 4, 'C'], [7, 0, 4, 'G'],
    [10, 0, 4, 'Ab'], [11, 0, 4, 'Bb'], [12, 0, 4, 'C'], [13, 0, 4, 'C'],
  ]);

  // the on-screen words (no voiceover: a text-led short)
  const subtitles = [
    { t: 0.15, end: T(2), kicker: '', text: 'Te aprendes UN tema…' },
    { t: ev.talk1, end: T(4), kicker: '1996 · Jornadas de la comarca', text: '…lo cuentas una vez…' },
    { t: ev.talk2, end: T(6), kicker: '2009 · Congreso Nacional', text: '…y otra…' },
    { t: ev.talk3, end: T(8), kicker: '2026 · Congreso MUNDIAL', text: '…y OTRA. Treinta años.' },
    { t: ev.scratch, end: ev.stare, kicker: '', text: '' },
    { t: ev.stare, end: ev.crown, kicker: '', text: '¿O-otro… tema?' },
    { t: ev.crown, end: ev.end, kicker: '', text: 'Y te crees una eminencia.' },
  ];

  // the voiceover: an AI narrator voice cloned with F5-TTS (voice/*.wav); the asker and the doctor are the
  // same voice pitch-shifted. Every line starts here, so the music ducks and the pictures pop on these times.
  const vo = [
    { id: 'n1', at: 0.35, dur: 0.96, who: 'narrator' },
    { id: 'n1b', at: T(1, 1), dur: 0.69, who: 'narrator' },
    { id: 'n2', at: T(2, 1.5), dur: 1.18, who: 'narrator' },
    { id: 'n3', at: T(4, 1.5), dur: 0.51, who: 'narrator' },
    { id: 'n4', at: T(6, 1.5), dur: 1.70, who: 'narrator' },
    { id: 'q', at: T(8, 0.5), dur: 1.23, who: 'asker' },
    { id: 'd', at: T(9, 1), dur: 0.82, who: 'doctor' },
    { id: 'n5', at: T(10, 2), dur: 1.53, who: 'narrator' },
    { id: 'e1', at: T(12) + 0.05, dur: 0.74, who: 'narrator' },
    { id: 'e2', at: T(12, 2), dur: 0.84, who: 'narrator' },
    { id: 'e3', at: T(13), dur: 0.81, who: 'narrator' },
    { id: 'n7', at: T(13, 2), dur: 1.05, who: 'narrator' }
  ];
  const endPops = ['e1', 'e2', 'e3'].map((id) => vo.find((v) => v.id === id).at);

  const markers = {
    idea: { t: ev.idea, sync: 'av' }, // lightbulb pop + bell
    talk1: { t: ev.talk1, sync: 'av' }, // slide click + jingle
    talk2: { t: ev.talk2, sync: 'av' },
    drop: { t: ev.talk3, sync: 'av' }, // the stadium drop
    scratch: { t: ev.scratch, sync: 'av' }, // record scratch + freeze
    stare: { t: ev.stare, sync: 'av' }, // bwomp + cut
    crown: { t: ev.crown, sync: 'av' }, // EMINENCIA stamp + fanfare
    end: ev.end,
  };

  const SCORE = { FPS, FORMAT, W, H, SAFE, DURATION, clock, T, BEAT, S, m, chords, chordAt, ev, talks, hooks, subtitles, markers, vo, endPops };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
