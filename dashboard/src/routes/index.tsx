import { fetch } from "@/api/client";
import { removeAuthToken, getAuthToken } from "@/api/auth";
import { createFileRoute, redirect } from "@tanstack/react-router";

import { DashboardPage } from "@/pages/dashboard/DashboardPage";

export const Route = createFileRoute("/")({
  beforeLoad: async () => {
    const token = getAuthToken();
    if (!token) throw redirect({ to: "/login" });
    try {
      await fetch("/admin");
    } catch (err) {
      const status = (err as { response?: { status?: number } })?.response?.status;
      if (status === 401 || status === 403) {
        removeAuthToken();
        throw redirect({ to: "/login" });
      }
      // Backend unreachable (network error) or erroring — block the app on
      // the offline screen instead of rendering a dead admin panel.
      throw redirect({ to: "/offline" });
    }
  },
  component: DashboardPage,
});
