import { fetch } from "@/api/client";
import type { FilterUsageType, ProtocolType } from "@/api/system";
import type { NodeStatus } from "@/api/nodes";
import { isNetworkError, notifyConnectionError } from "@/lib/toast";
import type { QueryClient } from "@tanstack/react-query";
import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { useEffect } from "react";
import { z } from "zod";

export const userStatusSchema = z.enum(["active", "disabled", "limited", "expired", "on_hold"]);
export type UserStatus = z.infer<typeof userStatusSchema>;

export type Status = UserStatus | NodeStatus;

export const dataLimitResetStrategySchema = z.enum(["no_reset", "day", "week", "month", "year"]);
export type DataLimitResetStrategy = z.infer<typeof dataLimitResetStrategySchema>;

export const proxySchema = z.object({
  vmess: z.object({ id: z.string().optional() }).optional(),
  vless: z.object({ id: z.string().optional(), flow: z.string().optional() }).optional(),
  trojan: z.object({ password: z.string().optional() }).optional(),
  shadowsocks: z
    .object({ password: z.string().optional(), method: z.string().optional() })
    .optional(),
});
export type ProxyType = z.infer<typeof proxySchema>;

export type ProxyKeys = ProtocolType[];

export const userInboundsSchema = z.record(z.string(), z.array(z.string()));
export type UserInbounds = z.infer<typeof userInboundsSchema>;

export const userSchema = z.object({
  proxies: proxySchema,
  expire: z.number().nullable(),
  data_limit: z.number().nullable(),
  data_limit_reset_strategy: dataLimitResetStrategySchema,
  on_hold_expire_duration: z.number().nullable(),
  lifetime_used_traffic: z.number(),
  username: z.string(),
  used_traffic: z.number(),
  status: userStatusSchema,
  links: z.array(z.string()),
  subscription_url: z.string(),
  inbounds: userInboundsSchema,
  note: z.string(),
  online_at: z.string(),
});
export type User = z.infer<typeof userSchema>;

export type UserCreate = Pick<
  User,
  | "inbounds"
  | "proxies"
  | "expire"
  | "data_limit"
  | "data_limit_reset_strategy"
  | "on_hold_expire_duration"
  | "username"
  | "status"
  | "note"
>;

export type FilterType = {
  search?: string;
  limit?: number;
  offset?: number;
  sort: string;
  status?: UserStatus;
};

export const userUsageSchema = z.object({
  usages: z.array(z.object({ node_name: z.string(), used_traffic: z.number() })),
});
export type UserUsageResponse = z.infer<typeof userUsageSchema>;

export const USERS_QUERY_KEY = ["users"];

const getUsers = (filters: FilterType) => {
  const query: FilterType = { ...filters };
  for (const key in query) {
    if (!query[key as keyof FilterType]) delete query[key as keyof FilterType];
  }
  return fetch<{ users: User[]; total: number }>("/users", { query });
};

export const useUsers = (filters: FilterType) => {
  const query = useQuery<{ users: User[]; total: number }, Error>({
    queryKey: [...USERS_QUERY_KEY, filters],
    queryFn: () => getUsers(filters),
    retry: false,
    refetchOnWindowFocus: false,
    placeholderData: keepPreviousData,
  });

  useEffect(() => {
    if (query.isError && isNetworkError(query.error)) notifyConnectionError();
  }, [query.isError, query.error]);

  return query;
};

export const createUser = (body: UserCreate) => fetch<void>("/user", { method: "POST", body });
export const updateUser = (body: UserCreate) =>
  fetch<void>(`/user/${body.username}`, { method: "PUT", body });
export const deleteUser = (username: string) =>
  fetch<void>(`/user/${username}`, { method: "DELETE" });
export const getUserUsage = (username: string, query: FilterUsageType) =>
  fetch<UserUsageResponse>(`/user/${username}/usage`, { method: "GET", query });
export const resetUserUsage = (username: string) =>
  fetch<void>(`/user/${username}/reset`, { method: "POST" });
export const revokeSubscription = (username: string) =>
  fetch<User>(`/user/${username}/revoke_sub`, { method: "POST" });
export const resetAllUsage = () => fetch<void>("/users/reset", { method: "POST" });

export const invalidateUsers = (queryClient: QueryClient) =>
  queryClient.invalidateQueries({ queryKey: USERS_QUERY_KEY });
