import React from "react";
import type { Anchors } from "./Clip3d";

type Corner = readonly [number, number];

/** The CSS matrix that lays a `wide` by `high` rectangle on four points, clockwise from its top left. */
export const onto = (wide: number, high: number, [p0, p1, p2, p3]: readonly Corner[]) => {
  const [dx1, dy1] = [p1[0] - p2[0], p1[1] - p2[1]];
  const [dx2, dy2] = [p3[0] - p2[0], p3[1] - p2[1]];
  const [sx, sy] = [p0[0] - p1[0] + p2[0] - p3[0], p0[1] - p1[1] + p2[1] - p3[1]];
  const all = dx1 * dy2 - dx2 * dy1;
  const g = (sx * dy2 - dx2 * sy) / all;
  const h = (dx1 * sy - sx * dy1) / all;
  const a = (p1[0] - p0[0] + g * p1[0]) / wide;
  const b = (p1[1] - p0[1] + g * p1[1]) / wide;
  const c = (p3[0] - p0[0] + h * p3[0]) / high;
  const d = (p3[1] - p0[1] + h * p3[1]) / high;
  return `matrix3d(${[a, b, 0, g / wide, c, d, 0, h / high, 0, 0, 1, 0, p0[0], p0[1], 0, 1].join(",")})`;
};

/** Writing on a sheet of paper in the picture. film3d says where its corners are, as `<name>_0` to `<name>_3`. */
export const Pinned: React.FC<{
  anchors: Anchors;
  name: string;
  frame: number;
  wide: number;
  high: number;
  children: React.ReactNode;
}> = ({ anchors, name, frame, wide, high, children }) => {
  const seen = anchors[String(frame)];
  const corners = [0, 1, 2, 3].map((k) => seen?.[`${name}_${k}`]);
  if (corners.some((c) => !c)) return null;
  const px = corners.map((c) => [c[0] * 1920, c[1] * 1080] as const);
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: wide, height: high, transformOrigin: "0 0", transform: onto(wide, high, px) }}>
      {children}
    </div>
  );
};
