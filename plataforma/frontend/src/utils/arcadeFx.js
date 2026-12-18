/**
 * Sintetizador 8-bit puro via Web Audio API para efeitos CRT Dark Arcade.
 * Falha silenciosamente caso AudioContext não exista ou esteja bloqueado.
 */

let audioCtx = null;

function getContext() {
  if (typeof window === "undefined") return null;
  const Ctx = window.AudioContext || window.webkitAudioContext;
  if (!Ctx) return null;
  if (!audioCtx) {
    audioCtx = new Ctx();
  }
  if (audioCtx.state === "suspended") {
    audioCtx.resume?.().catch(() => {});
  }
  return audioCtx;
}

function playSequence(notes, enabled = true) {
  if (!enabled) return;
  try {
    const ctx = getContext();
    if (!ctx) return;
    const now = ctx.currentTime + 0.01;
    let offset = 0;

    notes.forEach(({ freq, dur = 0.08, type = "square", vol = 0.08, gap = 0.015 }) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, now + offset);

      gain.gain.setValueAtTime(0.0001, now + offset);
      gain.gain.linearRampToValueAtTime(vol, now + offset + 0.01);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + offset + dur);

      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now + offset);
      osc.stop(now + offset + dur + 0.02);

      offset += dur + gap;
    });
  } catch {
    // Falha silenciosa se Web Audio estiver indisponível
  }
}

export function playFlagSound(enabled = true) {
  playSequence(
    [
      { freq: 523.25, dur: 0.065, type: "square", vol: 0.075 },
      { freq: 659.25, dur: 0.065, type: "square", vol: 0.075 },
      { freq: 783.99, dur: 0.075, type: "square", vol: 0.08 },
      { freq: 1046.5, dur: 0.14, type: "square", vol: 0.085 },
    ],
    enabled
  );
}

export function playBossClearSound(enabled = true) {
  playSequence(
    [
      { freq: 523.25, dur: 0.07, type: "square", vol: 0.08 },
      { freq: 659.25, dur: 0.07, type: "square", vol: 0.08 },
      { freq: 783.99, dur: 0.07, type: "square", vol: 0.085 },
      { freq: 987.77, dur: 0.08, type: "square", vol: 0.085 },
      { freq: 1046.5, dur: 0.12, type: "square", vol: 0.09 },
      { freq: 783.99, dur: 0.07, type: "triangle", vol: 0.09 },
      { freq: 1046.5, dur: 0.24, type: "square", vol: 0.095 },
    ],
    enabled
  );
}

export function playMedalSound(enabled = true) {
  playSequence(
    [
      { freq: 659.25, dur: 0.07, type: "triangle", vol: 0.09 },
      { freq: 830.61, dur: 0.07, type: "triangle", vol: 0.09 },
      { freq: 987.77, dur: 0.08, type: "square", vol: 0.07 },
      { freq: 1318.5, dur: 0.19, type: "triangle", vol: 0.095 },
    ],
    enabled
  );
}

export function playErrorSound(enabled = true) {
  playSequence(
    [
      { freq: 220, dur: 0.09, type: "sawtooth", vol: 0.07 },
      { freq: 155.56, dur: 0.14, type: "sawtooth", vol: 0.075 },
    ],
    enabled
  );
}
