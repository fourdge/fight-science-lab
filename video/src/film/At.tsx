import React from "react";
import { theme } from "../theme";

/** Something centred on a point near the top of one half of the picture, or anywhere else. */
export const At: React.FC<{ x: number; y: number; opacity?: number; children: React.ReactNode }> = ({
  x,
  y,
  opacity = 1,
  children,
}) => (
  <div
    style={{
      position: "absolute",
      left: x,
      top: y,
      translate: "-50% 0",
      opacity,
      fontFamily: theme.fonts.display,
      color: theme.colors.boneInk,
      textAlign: "center",
      whiteSpace: "nowrap",
    }}
  >
    {children}
  </div>
);
