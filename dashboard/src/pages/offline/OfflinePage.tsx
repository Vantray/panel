import { useQuery } from "@tanstack/react-query";
import { useNavigate } from "@tanstack/react-router";
import { useEffect, useState } from "react";
import { probeBackend } from "@/api/client";
import { notifyConnectionError } from "@/lib/toast";
import { OfflineCard } from "@/layout/OfflineCard";

export const OfflinePage = () => {
  const navigate = useNavigate();
  const [retrying, setRetrying] = useState(false);

  const probe = useQuery({
    queryKey: ["offline-probe"],
    queryFn: async () => {
      if (await probeBackend()) return true;
      throw new Error("backend unreachable");
    },
    refetchInterval: 5000,
    retry: false,
    refetchOnWindowFocus: true,
  });

  useEffect(() => {
    if (probe.data) navigate({ to: "/" });
  }, [probe.data, navigate]);

  const retry = async () => {
    setRetrying(true);
    const ok = await probeBackend();
    setRetrying(false);
    if (ok) {
      navigate({ to: "/" });
    } else {
      notifyConnectionError();
    }
  };

  return (
    <div className="fixed inset-0 z-90 flex items-center justify-center bg-background">
      <OfflineCard onRetry={() => void retry()} retrying={retrying || probe.isRefetching} />
    </div>
  );
};
