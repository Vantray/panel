import type { FC } from "react";

export const VantrayLogo: FC<{ className?: string }> = ({ className }) => (
  <svg viewBox="0 0 64 64" className={className} aria-hidden="true">
    <rect width="64" height="64" rx="14" className="fill-surface" />
    <g className="fill-accent">
      <rect x="9" y="14" width="6" height="36" rx="3" />
      <rect x="19" y="26" width="6" height="24" rx="3" />
      <rect x="39" y="26" width="6" height="24" rx="3" />
      <rect x="49" y="14" width="6" height="36" rx="3" />
    </g>
    <rect x="29" y="38" width="6" height="12" rx="3" className="fill-foreground" />
  </svg>
);
