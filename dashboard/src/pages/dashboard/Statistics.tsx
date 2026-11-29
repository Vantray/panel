import { ChartBarIcon, ChartPieIcon, UsersIcon } from "@heroicons/react/24/outline";
import { formatBytes, numberWithCommas } from "@/lib/format";
import { useSystem } from "@/api/system";
import { StatCard } from "@/components/StatCard";
import type { FC } from "react";
import { useTranslation } from "react-i18next";
import { cn } from "@/lib/utils";

export const Statistics: FC<{ className?: string }> = ({ className }) => {
  const { data: systemData, isPending } = useSystem();
  const { t } = useTranslation();

  return (
    <div
      className={cn(
        "flex flex-col gap-4 lg:flex-row lg:items-stretch lg:justify-between lg:gap-4",
        className,
      )}
    >
      <StatCard
        title={t("activeUsers")}
        isLoading={isPending}
        content={
          systemData && (
            <span className="flex items-end gap-1 text-3xl">
              {numberWithCommas(systemData.users_active)}
              <span className="pb-1 text-lg font-normal">
                / {numberWithCommas(systemData.total_user)}
              </span>
            </span>
          )
        }
        icon={<UsersIcon className="size-5" />}
      />
      <StatCard
        title={t("dataUsage")}
        isLoading={isPending}
        content={
          systemData && formatBytes(systemData.incoming_bandwidth + systemData.outgoing_bandwidth)
        }
        icon={<ChartBarIcon className="size-5" />}
      />
      <StatCard
        title={t("memoryUsage")}
        isLoading={isPending}
        content={
          systemData && (
            <span className="flex items-end gap-1 text-3xl">
              <span className="tabular-nums">{formatBytes(systemData.mem_used, 1, true)[0]}</span>
              <span className="pb-1 text-lg font-normal">
                {formatBytes(systemData.mem_used, 1, true)[1]} /{" "}
                {formatBytes(systemData.mem_total, 1)}
              </span>
            </span>
          )
        }
        icon={<ChartPieIcon className="size-5" />}
      />
    </div>
  );
};
