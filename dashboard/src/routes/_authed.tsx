import { fetch } from "@/api/client";
import { getAuthToken, removeAuthToken } from "@/api/auth";
import { Sidebar } from "@/layout/Sidebar";
import { createFileRoute, Outlet, redirect } from "@tanstack/react-router";

export const Route = createFileRoute("/_authed")({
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
  // Shared authed shell: future pages added under this layout get the sidebar.
  component: () => (
    <div className="flex min-h-screen">
      <Sidebar />
      <Outlet />
    </div>
  ),
});
