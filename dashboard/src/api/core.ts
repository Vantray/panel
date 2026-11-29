import { fetch } from "@/api/client";
import { useQuery } from "@tanstack/react-query";
import { z } from "zod";

export const coreInfoSchema = z.object({
  version: z.string().nullable(),
  started: z.boolean().nullable(),
  logs_websocket: z.string().nullable(),
});
export type CoreInfo = z.infer<typeof coreInfoSchema>;

export type CoreSettings = CoreInfo & { config: string };

const CORE_QUERY_KEY = ["core"];

const fetchCoreSettings = async (): Promise<CoreSettings> => {
  const [info, config] = await Promise.all([
    fetch<CoreInfo>("/core"),
    fetch<string>("/core/config"),
  ]);
  return { ...info, config };
};

/** Fetches on every enable (dialog open), mirroring the old fetch-on-open effect. */
export const useCore = (enabled: boolean) => {
  return useQuery<CoreSettings, Error>({
    queryKey: CORE_QUERY_KEY,
    queryFn: fetchCoreSettings,
    enabled,
    retry: false,
    refetchOnWindowFocus: false,
  });
};

export const updateCoreConfig = (body: string) =>
  fetch<void>("/core/config", { method: "PUT", body });

export const restartCore = () => fetch<void>("/core/restart", { method: "POST" });
