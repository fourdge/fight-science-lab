import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { theme } from "../theme";
import type { EvidenceBadgeSpec, VerificationStatus } from "../types";

type EvidenceBadgeProps = {
  badge: EvidenceBadgeSpec;
};

const statusConfig: Record<
  VerificationStatus,
  { color: string; tag: string; border: string }
> = {
  verified: {
    color: theme.colors.verifiedEmerald,
    tag: "VERIFIED SOURCE",
    border: "rgba(16, 185, 129, 0.42)",
  },
  modeled_prior: {
    color: theme.colors.kineticAmber,
    tag: "MODELED PRIOR",
    border: "rgba(245, 158, 11, 0.42)",
  },
  placeholder_needs_citation: {
    color: theme.colors.alertCrimson,
    tag: "PLACEHOLDER — NEEDS CITATION",
    border: "rgba(239, 68, 68, 0.50)",
  },
};

const tierLabelMap: Record<string, string> = {
  tier_1_empirical: "TIER 1 · EMPIRICAL",
  tier_2_editorial_record: "TIER 2 · EDITORIAL",
  tier_3_modeled_prior: "TIER 3 · MODELED PRIOR",
};

export const EvidenceBadge: React.FC<EvidenceBadgeProps> = ({ badge }) => {
  const frame = useCurrentFrame();
  const cfg = statusConfig[badge.status];
  const tierLabel = tierLabelMap[badge.evidence_tier] ?? badge.evidence_tier;

  const opacity = interpolate(frame, [0, 14], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <div
      style={{
        position: "absolute",
        top: theme.layout.safeY - 18,
        right: theme.layout.safeX,
        backgroundColor: theme.colors.obsidianScrim,
        border: `1px solid ${cfg.border}`,
        borderRadius: theme.layout.radiusSm,
        padding: "10px 16px",
        maxWidth: 520,
        opacity,
      }}
    >
      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          gap: 14,
          fontFamily: theme.fonts.mono,
          fontSize: 12,
          letterSpacing: 1.6,
          fontWeight: 700,
          color: cfg.color,
        }}
      >
        <span style={{ display: "flex", alignItems: "center", gap: 8 }}>
          <span
            style={{
              display: "inline-block",
              width: 7,
              height: 7,
              borderRadius: "50%",
              backgroundColor: cfg.color,
            }}
          />
          {cfg.tag}
        </span>
        <span style={{ color: theme.colors.boneMuted, fontWeight: 500 }}>
          {tierLabel}
        </span>
      </div>
      <div
        style={{
          marginTop: 4,
          fontFamily: theme.fonts.mono,
          fontSize: 13,
          color: theme.colors.boneInk,
        }}
      >
        {badge.source_label}
      </div>
      <div
        style={{
          marginTop: 2,
          fontFamily: theme.fonts.mono,
          fontSize: 12,
          color: theme.colors.boneMuted,
        }}
      >
        {badge.citation_ref}
      </div>
    </div>
  );
};
