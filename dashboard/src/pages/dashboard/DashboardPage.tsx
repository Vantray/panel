import { ConfirmDialogHost } from "@/components/ConfirmDialog";
import { useInbounds } from "@/api/system";
import { Footer } from "@/layout/Footer";
import { Header } from "@/layout/Header";
import { CoreSettingsDialog } from "./CoreSettingsDialog";
import { HostsDialog } from "./HostsDialog";
import { NodesDialog } from "./NodesDialog";
import { NodesUsageDialog } from "./NodesUsageDialog";
import { QRCodeDialog } from "./QRCodeDialog";
import { Statistics } from "./Statistics";
import { UserDialog } from "./UserDialog";
import { UserFilters } from "./UserFilters";
import { UsersTable } from "./UsersTable";

export const DashboardPage = () => {
  useInbounds();

  return (
    <div className="flex w-full min-w-0 flex-col justify-between px-6 py-4">
      <div className="w-full">
        <Header />
        <Statistics className="mt-4" />
        <UserFilters />
        <UsersTable />
        <UserDialog />
        <QRCodeDialog />
        <HostsDialog />
        <NodesDialog />
        <NodesUsageDialog />
        <CoreSettingsDialog />
        <ConfirmDialogHost />
      </div>
      <Footer />
    </div>
  );
};
