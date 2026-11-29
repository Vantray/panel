import { Modal } from "@heroui/react";
import { ChartPieIcon } from "@heroicons/react/24/outline";
import type { FC } from "react";
import { useTranslation } from "react-i18next";
import { useDashboard } from "@/stores/ui";
import { getNodesUsage } from "@/api/nodes";
import { Dialog } from "@/components/Dialog";
import { UsageChart } from "@/components/UsageChart";

export const NodesUsageDialog: FC = () => {
  const { isShowingNodesUsage, onShowingNodesUsage } = useDashboard();
  const { t } = useTranslation();

  const onClose = () => {
    onShowingNodesUsage(false);
  };

  return (
    <Dialog
      isOpen={isShowingNodesUsage}
      onClose={onClose}
      icon={<ChartPieIcon className="size-5" />}
      title={t("header.nodesUsage")}
      containerClassName="sm:max-w-2xl"
    >
      <Modal.Body>
        {isShowingNodesUsage && (
          <UsageChart
            height={400}
            donutClassName="mt-4 max-w-100"
            fetchUsage={(query) =>
              getNodesUsage(query).then((data) => ({
                series: data.usages.map((entry) => entry.uplink + entry.downlink),
                labels: data.usages.map((entry) => entry.node_name),
              }))
            }
          />
        )}
      </Modal.Body>
    </Dialog>
  );
};
