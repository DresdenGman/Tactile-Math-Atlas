// Finger-tracked tone. Pitch follows y. A hiss plays while y is negative.
// The main tone is not replaced by the hiss. Earcons are separate short notes.
// Nothing here is a recording of a student, and the mapping is not Desmos's code.

export function frequencyFor(y, ymin, ymax) {
  const span = Math.max(ymax - ymin, 1e-9);
  const t = Math.min(1, Math.max(0, (y - ymin) / span));
  return 220 * 2 ** (t * 2);
}

export function panFor(x, xmin, xmax) {
  const span = Math.max(xmax - xmin, 1e-9);
  return Math.min(1, Math.max(-1, ((x - xmin) / span) * 2 - 1));
}

export function createSonifier() {
  const AudioCtx = window.AudioContext || window.webkitAudioContext;
  const context = new AudioCtx();
  const master = context.createGain();
  master.gain.value = 0.9;
  master.connect(context.destination);

  const tone = context.createOscillator();
  tone.type = "sine";
  const harm = context.createOscillator();
  harm.type = "sine";
  const toneGain = context.createGain();
  toneGain.gain.value = 0.12;
  const harmGain = context.createGain();
  harmGain.gain.value = 0.03;
  const panner = context.createStereoPanner();
  tone.connect(toneGain).connect(panner);
  harm.connect(harmGain).connect(panner);
  panner.connect(master);
  tone.start();
  harm.start();

  const noiseBuffer = context.createBuffer(1, context.sampleRate * 2, context.sampleRate);
  const data = noiseBuffer.getChannelData(0);
  for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
  const noise = context.createBufferSource();
  noise.buffer = noiseBuffer;
  noise.loop = true;
  const filter = context.createBiquadFilter();
  filter.type = "highpass";
  filter.frequency.value = 1800;
  const noiseGain = context.createGain();
  noiseGain.gain.value = 0;
  noise.connect(filter).connect(noiseGain).connect(master);
  noise.start();

  const api = {
    context,
    osc: tone,
    osc2: harm,
    noise,
    gains: [master, toneGain, harmGain, noiseGain],
    muted: false,
  };
  window.__tactileAudio = api;

  function now() { return context.currentTime; }

  api.resume = () => context.resume();

  api.setPosition = ({ x, y, xmin, xmax, ymin, ymax }) => {
    if (api.muted) return;
    const t = now();
    if (!Number.isFinite(y)) {
      toneGain.gain.setTargetAtTime(0.0001, t, 0.03);
      noiseGain.gain.setTargetAtTime(0.0001, t, 0.03);
      return;
    }
    const freq = frequencyFor(y, ymin, ymax);
    tone.frequency.setTargetAtTime(freq, t, 0.015);
    harm.frequency.setTargetAtTime(freq * 2, t, 0.015);
    toneGain.gain.setTargetAtTime(0.12, t, 0.02);
    panner.pan.setTargetAtTime(panFor(x, xmin, xmax), t, 0.03);
    const hiss = y < 0 ? 0.16 : 0.0001;
    noiseGain.gain.setTargetAtTime(hiss, t, 0.02);
  };

  api.earcon = (kind) => {
    if (api.muted) return;
    const t = now();
    if (kind === "tick") {
      burst(t, [1400], 0.03, "square", 0.12);
      return;
    }
    if (kind === "zero") {
      burst(t, [880, 1318], 0.07, "sine", 0.16);
      return;
    }
    if (kind === "max") {
      burst(t, [523, 659, 784], 0.06, "triangle", 0.14);
      return;
    }
    if (kind === "min") {
      burst(t, [784, 587, 392], 0.07, "triangle", 0.14);
    }
  };

  function burst(start, notes, dur, type, peak) {
    notes.forEach((freq, i) => {
      const o = context.createOscillator();
      o.type = type;
      o.frequency.value = freq;
      const g = context.createGain();
      const t0 = start + i * dur;
      g.gain.setValueAtTime(0.0001, t0);
      g.gain.exponentialRampToValueAtTime(peak, t0 + 0.01);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
      o.connect(g).connect(master);
      o.start(t0);
      o.stop(t0 + dur + 0.02);
    });
  }

  api.stop = () => {
    api.muted = true;
    const t = now();
    toneGain.gain.setTargetAtTime(0.0001, t, 0.02);
    noiseGain.gain.setTargetAtTime(0.0001, t, 0.02);
  };

  api.unmute = () => { api.muted = false; };

  return api;
}

export function analyzeCurve(xs, ys, xticks, yticks) {
  const zeros = [];
  const maxima = [];
  const minima = [];
  const ticks = [];
  for (let i = 1; i < xs.length; i++) {
    const y0 = ys[i - 1];
    const y1 = ys[i];
    if (!Number.isFinite(y0) || !Number.isFinite(y1)) continue;
    if ((y0 < 0 && y1 >= 0) || (y0 > 0 && y1 <= 0)) {
      const denom = y1 - y0;
      const t = denom === 0 ? 0 : (0 - y0) / denom;
      zeros.push(xs[i - 1] + (xs[i] - xs[i - 1]) * t);
    }
    for (const tick of yticks) {
      if (tick === 0) continue;
      if ((y0 < tick && y1 >= tick) || (y0 > tick && y1 <= tick)) {
        const denom = y1 - y0;
        const t = denom === 0 ? 0 : (tick - y0) / denom;
        ticks.push(xs[i - 1] + (xs[i] - xs[i - 1]) * t);
      }
    }
  }
  for (const tick of xticks) {
    if (tick !== 0) ticks.push(tick);
  }
  for (let i = 1; i < ys.length - 1; i++) {
    if (!Number.isFinite(ys[i]) || !Number.isFinite(ys[i - 1]) || !Number.isFinite(ys[i + 1])) continue;
    if (ys[i] > ys[i - 1] && ys[i] > ys[i + 1]) maxima.push(xs[i]);
    if (ys[i] < ys[i - 1] && ys[i] < ys[i + 1]) minima.push(xs[i]);
  }
  ticks.sort((a, b) => a - b);
  return { zeros, maxima, minima, ticks };
}

export function crossings(marks, previous, next) {
  if (!Number.isFinite(previous) || previous === next) return false;
  const lo = Math.min(previous, next);
  const hi = Math.max(previous, next);
  return marks.some((mark) => mark > lo && mark <= hi);
}
