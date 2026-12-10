/**
 * The 2D finishing layer of a town-story Short (2026-12-09): Blender's graded frames underneath, then comic
 * stickers, then one-word captions, then the mixed audio. Same look as bounce/tools/post.py (Fredoka Bold, white,
 * thick black outline, yellow stickers), but every pop, wobble and slide is a real spring animation.
 */
import React, { useEffect, useState } from "react";
import {
  AbsoluteFill, Audio, Img, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame,
} from "remotion";

export type Caption = [number, number, string, string?]; // start s, end s, word, style ("word_hi" = big yellow)
export type Flash = { t: number; color?: string; half?: number; peak?: number; frames?: number };
export type Sticker = {
  t: number; dur: number; text: string; style?: string; color?: string; size?: number; side?: string;
  pos?: Record<string, [number, number, number]>; // frame (1-based) -> [u, v, head height] as fractions
};
export type ShortProps = {
  fps: number; width: number; height: number; frames: number;
  captions: Caption[]; stickers: Sticker[]; flashes?: Flash[]; audio?: string; font?: string;
  frame_fmt?: string; // e.g. "frames/f_{n}.jpg" (Snx frames); default "frames/{n}.png" ({n} = 4-digit frame, 1-based)
};

const useFont = (font?: string) => {
  const [handle] = useState(() => delayRender("font"));
  useEffect(() => {
    if (!font) { continueRender(handle); return; }
    const f = new FontFace("Fredoka", `url(${staticFile(font)})`, { weight: "100 700" });
    f.load().then((ff) => { (document.fonts as any).add(ff); continueRender(handle); })
      .catch(() => continueRender(handle));
  }, [font, handle]);
};

const outline = (px: number) => ({
  WebkitTextStroke: `${px}px #000`,
  paintOrder: "stroke fill" as const,
  textShadow: `0 ${px * 0.6}px ${px * 1.2}px rgba(0,0,0,0.45)`,
});

const Word: React.FC<{ c: Caption; fps: number; W: number; H: number }> = ({ c, fps, W, H }) => {
  const frame = useCurrentFrame();
  const local = frame - Math.round(c[0] * fps);
  const s = spring({ frame: local, fps, config: { damping: 11, stiffness: 260, mass: 0.6 } });
  const scale = interpolate(s, [0, 1], [0.6, 1]);
  const hi = c[3] === "word_hi";
  const size = (34 / 540) * W * 1.38 * (hi ? 1.3 : 1); // cap height 34/540 of the width -> font size
  return (
    <div style={{
      position: "absolute", left: 0, right: 0, top: H * 0.61 - size * 0.8, textAlign: "center",
      fontFamily: "Fredoka", fontWeight: 700, fontSize: size, color: hi ? "#ffd23f" : "#fff",
      transform: `scale(${scale})`,
      ...outline(size * 0.15),
    }}>{c[2]}</div>
  );
};

const StickerView: React.FC<{ st: Sticker; fps: number; W: number; H: number }> = ({ st, fps, W, H }) => {
  const frame = useCurrentFrame();
  const f0 = Math.round(st.t * fps);
  const n = Math.max(4, Math.round(st.dur * fps));
  const local = frame - f0;
  if (local < 0 || local >= n) return null;
  const pop = spring({ frame: local, fps, config: { damping: 8, stiffness: 300, mass: 0.5 } });
  const out = local > n - 4 ? Math.max(0, (n - local) / 4) : 1;
  const color = st.color || "#ffd23f";
  const size = (st.size || 1) * W * 0.062 * 1.38;
  const style = st.style || "pop";
  if (style === "banner") {
    const y = interpolate(pop, [0, 1], [-0.1, 0.06]) * H;
    return (
      <div style={{
        position: "absolute", left: 0, right: 0, top: y * out + (1 - out) * -0.1 * H, textAlign: "center",
        fontFamily: "Fredoka", fontWeight: 700, fontSize: size * 0.95, color, ...outline(size * 0.16),
      }}>{st.text}</div>
    );
  }
  // anchor: beside the head of the person it belongs to (positions exported per frame by story_render)
  const pos = st.pos || {};
  const key = String(frame + 1);
  let p = pos[key];
  if (!p) {
    const ks = Object.keys(pos).map(Number);
    if (ks.length) {
      const k = ks.reduce((a, b) => (Math.abs(b - (frame + 1)) < Math.abs(a - (frame + 1)) ? b : a));
      p = pos[String(k)];
    }
  }
  const [u, v, hh] = p || [0.5, 0.3, 0.08];
  let x = u * W, y = v * H;
  const hp = hh * H;
  const side = st.side && st.side !== "auto" ? st.side : x < W * 0.55 ? "right" : "left";
  const textW = size * 0.62 * st.text.length;
  const dx = side === "top" ? 0 : (hp * 1.1 + textW / 2) * (side === "right" ? 1 : -1);
  x = Math.min(W - textW * 0.55, Math.max(textW * 0.55, x + dx));
  y = Math.min(H * 0.5, Math.max(H * 0.07, y - hp * (side === "top" ? 1.6 : 1.2) - size * 0.4));
  const wobble = local > 3 ? 6 * Math.sin((local / fps) * 9) : 0;
  const rot = (side === "right" ? -8 : 8) + wobble;
  return (
    <div style={{
      position: "absolute", left: x, top: y, transform: `translate(-50%,-50%) rotate(${rot}deg) scale(${pop * out})`,
      fontFamily: "Fredoka", fontWeight: 700, fontSize: size, color, whiteSpace: "nowrap", ...outline(size * 0.16),
    }}>{st.text}</div>
  );
};

const flashAlpha = (fl: Flash[], t: number): [number, string] => {
  // same curve as post.py: one full frame, then exponential fade with a half-life of `half` 30-fps frames
  let a = 0, col = "#ffffff";
  for (const e of fl) {
    const dt = (t - e.t) * 30;
    if (dt < 0 || dt > (e.frames ?? 30)) continue;
    const v = (e.peak ?? 1) * Math.pow(0.5, dt / Math.max(0.1, e.half ?? 3));
    if (v > a) { a = v; col = e.color || "#ffffff"; }
  }
  return [a >= 0.02 ? a : 0, col];
};

export const Short: React.FC<ShortProps> = (p) => {
  useFont(p.font);
  const frame = useCurrentFrame();
  const t = frame / p.fps;
  const word = p.captions.find((c) => c[0] <= t + 1e-6 && t < c[1]);
  const pad = String(frame + 1).padStart(4, "0");
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile((p.frame_fmt ?? "frames/{n}.png").replace("{n}", pad))} style={{ width: "100%", height: "100%" }} />
      {(() => { const [fa, fc] = flashAlpha(p.flashes || [], t);
        return fa > 0 ? <AbsoluteFill style={{ backgroundColor: fc, opacity: Math.min(1, fa) }} /> : null; })()}
      {p.stickers.map((st, i) => <StickerView key={i} st={st} fps={p.fps} W={p.width} H={p.height} />)}
      {word ? <Word key={word[0]} c={word} fps={p.fps} W={p.width} H={p.height} /> : null}
      {p.audio ? <Audio src={staticFile(p.audio)} /> : null}
    </AbsoluteFill>
  );
};
