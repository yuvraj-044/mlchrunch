"use client";

import React from "react";

const PIXEL_PALETTE: Record<string, string> = {
  K: "#1d1b18",
  L: "#1d1b18",
  O: "#d0683a",
  W: "#fbf6ee",
};

const PIXEL_ROWS = [
  ".....OO.....",
  ".....LL.....",
  ".KKKKKKKKKK.",
  ".KOOOOOOOOK.",
  "LKOWWOOWWOKL",
  "LKOWWOOWWOKL",
  ".KOOOOOOOOK.",
  ".KOKKKKKKOK.",
  ".KOOOOOOOOK.",
  ".KKKKKKKKKK.",
  "....LLLL....",
  "..LLLLLLLL..",
];

const RECTS = PIXEL_ROWS.flatMap((row, y) => {
  const out: Array<{ x: number; y: number; w: number; c: string; limb: boolean }> = [];
  let x = 0;
  while (x < row.length) {
    const ch = row[x];
    if (ch === ".") {
      x += 1;
      continue;
    }
    let end = x;
    while (end < row.length && row[end] === ch) end += 1;
    out.push({ x, y, w: end - x, c: PIXEL_PALETTE[ch], limb: ch === "L" });
    x = end;
  }
  return out;
});

export function BrandLogo({ size = 30 }: { size?: number }) {
  return (
    <svg className="plogo" viewBox="0 0 12 12" width={size} height={size} aria-hidden="true" shapeRendering="crispEdges">
      {RECTS.map((r, i) => (
        <rect key={i} className={r.limb ? "limb" : undefined} x={r.x} y={r.y} width={r.w} height={1.02} fill={r.c} />
      ))}
    </svg>
  );
}
