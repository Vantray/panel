import { fetch } from "@/api/client";
import { RELEASES_URL } from "@/constants";
import { isNetworkError, notifyConnectionError } from "@/lib/toast";
import { useQuery } from "@tanstack/react-query";
import { useEffect } from "react";
import { $fetch } from "ofetch";
import { z } from "zod";

export const systemInfoSchema = z.object({
  version: z.string(),
  users_active: z.number(),
  total_user: z.number(),
  incoming_bandwidth: z.number(),
  outgoing_bandwidth: z.number(),
  mem_total: z.number(),
  mem_used: z.number(),
});
export type SystemInfo = z.infer<typeof systemInfoSchema>;

export type ProtocolType = "vmess" | "vless" | "trojan" | "shadowsocks";

export type InboundType = {
  tag: string;
  protocol: ProtocolType;
  network: string;
  tls: string;
  port?: number;
};

export type Inbounds = Map<ProtocolType, InboundType[]>;
export type InboundsResponse = Record<string, InboundType[]>;

export type FilterUsageType = {
  start?: string;
  end?: string;
};

export const SYSTEM_QUERY_KEY = ["system"];

/** Polls backend stats every 5 seconds (dashboard statistics row). */
export const useSystem = () => {
  return useQuery<SystemInfo, Error>({
    queryKey: SYSTEM_QUERY_KEY,
    queryFn: () => fetch<SystemInfo>("/system"),
    refetchInterval: 5000,
    refetchOnWindowFocus: false,
  });
};

/** Read-only accessor for the cached system info (footer version); never polls. */
export const useSystemVersion = () => {
  const query = useQuery<SystemInfo, Error>({
    queryKey: SYSTEM_QUERY_KEY,
    enabled: false,
    refetchOnWindowFocus: false,
  });
  return query.data?.version ?? null;
};

export type Release = {
  tag_name: string;
  html_url: string;
};

export const RELEASE_QUERY_KEY = ["latest-release"];

/**
 * Latest published release on GitHub, for the sidebar update check.
 * Deliberately uses the bare ofetch client: the authed wrapper would attach
 * the admin token to an external request. Failures (no releases yet, rate
 * limit, no network) stay silent — the sidebar just shows the plain version.
 */
export const useLatestRelease = () => {
  return useQuery<Release, Error>({
    queryKey: RELEASE_QUERY_KEY,
    queryFn: () => $fetch<Release>(RELEASES_URL),
    staleTime: 30 * 60 * 1000,
    retry: false,
    refetchOnWindowFocus: false,
  });
};

const INBOUNDS_QUERY_KEY = ["inbounds"];

const fetchInbounds = async () => {
  const inbounds = await fetch<InboundsResponse>("/inbounds");
  const entries =
    inbounds && typeof inbounds === "object" && !Array.isArray(inbounds)
      ? Object.entries(inbounds)
      : [];
  return new Map(entries) as Inbounds;
};

export const useInbounds = () => {
  const query = useQuery<Inbounds, Error>({
    queryKey: INBOUNDS_QUERY_KEY,
    queryFn: fetchInbounds,
    retry: false,
    refetchOnWindowFocus: false,
  });

  useEffect(() => {
    if (query.isError && isNetworkError(query.error)) notifyConnectionError();
  }, [query.isError, query.error]);

  return query;
};
