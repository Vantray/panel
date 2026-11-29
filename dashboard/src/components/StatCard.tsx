import { Skeleton } from "@heroui/react";
import type { FC, ReactNode } from "react";

export type StatCardProps = {
  title: string;
  content?: ReactNode;
  icon: ReactNode;
  isLoading?: boolean;
};

/** Icon + title + big value card used by the statistics row. */
export const StatCard: FC<StatCardProps> = ({ title, content, icon, isLoading }) => {
  return (
    <div className="flex w-full flex-row items-center justify-between rounded-xl border border-border bg-surface p-6 shadow-surface">
      <div className="flex items-center gap-4">
        <div className="relative flex items-center justify-center rounded-lg bg-accent-soft p-2 text-accent-soft-foreground">
          {icon}
        </div>
        <p className="text-sm font-medium text-muted">{title}</p>
      </div>
      {isLoading ? (
        <Skeleton className="h-8 w-20 rounded-md" />
      ) : (
        <p className="mt-2 text-3xl font-semibold tabular-nums">{content}</p>
      )}
    </div>
  );
};
