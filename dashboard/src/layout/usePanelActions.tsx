import { invalidateUsers, resetAllUsage } from "@/api/users";
import { AdminQueryKey } from "@/api/auth";
import { useConfirm } from "@/hooks/useConfirm";
import { generateSuccessMessage } from "@/lib/toast";
import { useDashboard } from "@/stores/ui";
import { useNavigate } from "@tanstack/react-router";
import { useQueryClient } from "@tanstack/react-query";
import { DocumentMinusIcon } from "@heroicons/react/24/outline";
import { useTranslation } from "react-i18next";

/**
 * Panel-wide actions shared by the sidebar and the mobile header menu:
 * settings dialogs (via the dashboard UI store), the danger-zone reset,
 * core settings and logout.
 */
export const usePanelActions = () => {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const confirm = useConfirm();
  const { onEditingHosts, onEditingNodes, onShowingNodesUsage } = useDashboard();

  const resetAllUsageAction = () => {
    void confirm({
      title: t("resetAllUsage.title"),
      message: t("resetAllUsage.prompt"),
      tone: "danger",
      icon: <DocumentMinusIcon className="size-5" />,
      confirmLabel: t("reset"),
      action: async () => {
        await resetAllUsage();
        invalidateUsers(queryClient);
        generateSuccessMessage(t("resetAllUsage.success"));
      },
    });
  };

  const logout = () => {
    queryClient.removeQueries({ queryKey: AdminQueryKey });
    navigate({ to: "/login" });
  };

  return {
    hosts: () => onEditingHosts(true),
    nodes: () => onEditingNodes(true),
    nodesUsage: () => onShowingNodesUsage(true),
    resetAllUsage: resetAllUsageAction,
    core: () => useDashboard.setState({ isEditingCore: true }),
    logout,
  };
};
