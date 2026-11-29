import { formatBytes } from "@/lib/format";
import { cn } from "@/lib/utils";
import type { ReactNode } from "react";

export type UsageBarProps = {
  used: number;
  total: number | null;
  totalLabel?: ReactNode;
  right?: ReactNode;
  compact?: boolean;
};

export const UsageBar = ({ used, total, totalLabel, right, compact = false }: UsageBarProps) => {
  const isUnlimited = total === 0 || total === null;
  const isReached = !isUnlimited && (used / total) * 100 >= 100;
  const percent = isUnlimited ? 100 : Math.min((used / total) * 100, 100);
  const resolvedTotal =
    totalLabel ?? (isUnlimited ? <span className="font-system-ui">∞</span> : formatBytes(total));

  if (compact) {
    return (
      <div className="flex items-center justify-between text-xs font-medium text-muted">
        <span>
          {formatBytes(used)} / {resolvedTotal}
        </span>
      </div>
    );
  }

  return (
    <div className="w-full">
      <div className="h-1.75 w-full overflow-hidden rounded-full bg-default">
        <div
          className={cn(
            "h-full rounded-full transition-[width]",
            isReached ? "bg-danger" : "bg-accent",
          )}
          style={{ width: `${percent}%` }}
        />
      </div>
      <div className="mt-1 flex items-center justify-between text-xs font-medium text-muted">
        <span>
          {formatBytes(used)} / {resolvedTotal}
        </span>
        {right}
      </div>
    </div>
  );
};
