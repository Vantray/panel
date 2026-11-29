import { fetch } from "@/api/client";
import { useQuery } from "@tanstack/react-query";
import { z } from "zod";

export const proxyHostSchema = z.object({
  remark: z.string(),
  address: z.string(),
  port: z.number().nullable(),
  path: z.string().nullable(),
  sni: z.string().nullable(),
  host: z.string().nullable(),
  mux_enable: z.boolean().optional(),
  allowinsecure: z.boolean().nullable().optional(),
  is_disabled: z.boolean().optional(),
  fragment_setting: z.string().nullable().optional(),
  noise_setting: z.string().nullable().optional(),
  random_user_agent: z.boolean().optional(),
  security: z.string().optional(),
  alpn: z.string().optional(),
  fingerprint: z.string().optional(),
  use_sni_as_host: z.boolean().optional(),
});
export type ProxyHost = z.infer<typeof proxyHostSchema>;

export const proxyHostSecuritySchema = z.enum(["inbound_default", "none", "tls"]);
export type ProxyHostSecurity = z.infer<typeof proxyHostSecuritySchema>;

export type HostsSchema = Record<string, ProxyHost[]>;

const HOSTS_QUERY_KEY = ["hosts"];

export const getHosts = () => fetch<HostsSchema>("/hosts");
export const saveHosts = (body: HostsSchema) => fetch<void>("/hosts", { method: "PUT", body });

export const useHosts = (enabled: boolean) => {
  return useQuery<HostsSchema, Error>({
    queryKey: HOSTS_QUERY_KEY,
    queryFn: getHosts,
    enabled,
    retry: false,
    refetchOnWindowFocus: false,
  });
};
