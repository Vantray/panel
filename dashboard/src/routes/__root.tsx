import { createRootRoute, Navigate, Outlet } from "@tanstack/react-router";
import { TanStackRouterDevtools } from "@tanstack/react-router-devtools";
import { BackendGate } from "@/layout/BackendGate";

export const Route = createRootRoute({
  component: () => (
    <>
      <Outlet />
      <BackendGate />
      <TanStackRouterDevtools position="bottom-right" />
    </>
  ),
  notFoundComponent: () => <Navigate to="/" />,
});
