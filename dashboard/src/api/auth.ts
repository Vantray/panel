import { fetch } from "@/api/client";
import { useQuery } from "@tanstack/react-query";
import { z } from "zod";

const TOKEN_STORAGE_KEY = "token";

export const getAuthToken = () => localStorage.getItem(TOKEN_STORAGE_KEY);
export const setAuthToken = (token: string) => localStorage.setItem(TOKEN_STORAGE_KEY, token);
export const removeAuthToken = () => localStorage.removeItem(TOKEN_STORAGE_KEY);

export const adminSchema = z.object({
  discord_webook: z.string(),
  is_sudo: z.boolean(),
  telegram_id: z.union([z.number(), z.string()]),
  username: z.string(),
});
export type Admin = z.infer<typeof adminSchema>;

const EMPTY_ADMIN: Admin = {
  discord_webook: "",
  is_sudo: false,
  telegram_id: "",
  username: "",
};

export const AdminQueryKey = ["admin-query-key"];

export const loginAdmin = (username: string, password: string) => {
  const formData = new FormData();
  formData.append("username", username);
  formData.append("password", password);
  formData.append("grant_type", "password");
  return fetch<{ access_token: string }>("/admin/token", {
    method: "post",
    body: formData,
  });
};

const fetchAdmin = async () => {
  return await fetch<Admin>("/admin");
};

export const useAdmin = () => {
  const query = useQuery<Admin, Error>({
    queryKey: AdminQueryKey,
    queryFn: fetchAdmin,
    staleTime: 60_000,
    refetchOnWindowFocus: false,
  });

  return {
    admin: query.data ?? EMPTY_ADMIN,
    isAdminPending: query.isPending,
    isAdminSuccess: query.isSuccess,
  };
};
