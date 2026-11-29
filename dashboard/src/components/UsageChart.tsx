import { DonutChart } from "@/components/charts/DonutChart";
import { UsageFilter } from "@/components/charts/UsageFilter";
import type { FilterUsageType } from "@/types";
import dayjs from "@/lib/dayjs";
import { cn } from "@/lib/utils";
import { useEffect, useRef, useState, type FC } from "react";

export type UsageChartProps = {
  fetchUsage: (query: FilterUsageType) => Promise<{ series: number[]; labels: string[] }>;
  height?: number;
  defaultFilter?: string;
  containerClassName?: string;
  donutClassName?: string;
};

export const UsageChart: FC<UsageChartProps> = ({
  fetchUsage,
  height = 320,
  defaultFilter = "1m",
  containerClassName,
  donutClassName,
}) => {
  const [usage, setUsage] = useState<{ series: number[]; labels: string[] }>({
    series: [],
    labels: [],
  });
  const [filter, setFilter] = useState(defaultFilter);

  const fetchUsageRef = useRef(fetchUsage);
  useEffect(() => {
    fetchUsageRef.current = fetchUsage;
  }, [fetchUsage]);

  useEffect(() => {
    void fetchUsageRef
      .current({
        start: dayjs().utc().subtract(30, "day").format("YYYY-MM-DDTHH:00:00"),
      })
      .then(setUsage);
  }, []);

  return (
    <div className={cn("flex flex-col items-center gap-4", containerClassName)}>
      <UsageFilter
        defaultValue={filter}
        onChange={(nextFilter, query) => {
          setFilter(nextFilter);
          void fetchUsageRef.current(query).then(setUsage);
        }}
      />
      <div className={cn("w-full", donutClassName)}>
        <DonutChart series={usage.series} labels={usage.labels} height={height} />
      </div>
    </div>
  );
};
