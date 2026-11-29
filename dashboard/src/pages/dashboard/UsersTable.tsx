import { Button, Tooltip, type SortDescriptor } from "@heroui/react";
import {
  CheckIcon,
  ClipboardIcon,
  LinkIcon,
  PencilSquareIcon,
  QrCodeIcon,
} from "@heroicons/react/24/outline";
import { createColumnHelper } from "@tanstack/react-table";
import { DataTable, type DataTableFeatures } from "@/components/DataTable";
import { useDashboard } from "@/stores/ui";
import { useUsers } from "@/api/users";
import { resetStrategy } from "@/constants";
import { formatBytes } from "@/lib/format";
import { setUsersPerPageLimitSize } from "@/lib/userPreference";
import { copyText } from "@/lib/utils";
import { useEffect, useMemo, useState, type FC } from "react";
import { useTranslation } from "react-i18next";
import type { User } from "@/types";
import { EmptyState } from "@/components/EmptyState";
import { OnlineBadge } from "@/components/OnlineBadge";
import { OnlineStatus } from "@/components/OnlineStatus";
import { Pagination } from "@/components/Pagination";
import { StatusBadge } from "@/components/StatusBadge";
import { UsageBar } from "@/components/UsageBar";

type SortColumn = "username" | "expire" | "used_traffic";

const SORTABLE_COLUMNS: SortColumn[] = ["username", "expire", "used_traffic"];

const columnHelper = createColumnHelper<DataTableFeatures, User>();

const sortToDescriptor = (sort: string): SortDescriptor | null => {
  const column = sort.startsWith("-") ? sort.slice(1) : sort;
  if (!SORTABLE_COLUMNS.includes(column as SortColumn)) return null;
  return {
    column: column === "expire" ? "status" : column,
    direction: sort.startsWith("-") ? "descending" : "ascending",
  };
};

const descriptorToSort = (descriptor: SortDescriptor): string => {
  const column = descriptor.column === "status" ? "expire" : String(descriptor.column);
  return descriptor.direction === "descending" ? `-${column}` : column;
};

export const UsersTable: FC = () => {
  const { filters, onEditingUser, onFilterChange, onCreateUser, setQRCode, setSubLink } =
    useDashboard();
  const { data } = useUsers(filters);
  const users = data?.users ?? [];
  const total = data?.total ?? 0;

  const { t } = useTranslation();

  const sortDescriptor = useMemo(() => sortToDescriptor(filters.sort), [filters.sort]);

  const isFiltered = users.length !== total;

  const columns = useMemo(
    () =>
      columnHelper.columns([
        columnHelper.accessor("username", {
          header: t("username"),
          cell: ({ row }) => (
            <div className="flex items-center">
              <OnlineBadge lastOnline={row.original.online_at} />
              <span className="ml-2 truncate font-medium">{row.original.username}</span>
              <OnlineStatus lastOnline={row.original.online_at} />
            </div>
          ),
        }),
        columnHelper.accessor("expire", {
          id: "status",
          header: `${t("usersTable.status")}${filters.status ? `: ${filters.status}` : ""}`,
          cell: ({ row }) => (
            <StatusBadge expiryDate={row.original.expire} status={row.original.status} />
          ),
        }),
        columnHelper.accessor("used_traffic", {
          header: t("usersTable.dataUsage"),
          cell: ({ row }) => {
            const user = row.original;
            const totalLabel =
              user.data_limit === 0 || user.data_limit === null ? (
                <span className="font-system-ui">∞</span>
              ) : (
                formatBytes(user.data_limit) +
                (user.data_limit_reset_strategy && user.data_limit_reset_strategy !== "no_reset"
                  ? " " +
                    t(
                      "userDialog.resetStrategy" +
                        (resetStrategy.find(
                          (entry) => entry.value === user.data_limit_reset_strategy,
                        )?.title ?? "No"),
                    )
                  : "")
              );
            return (
              <UsageBar
                used={user.used_traffic}
                total={user.data_limit}
                totalLabel={totalLabel}
                right={
                  <span>
                    {t("usersTable.total")}: {formatBytes(user.lifetime_used_traffic)}
                  </span>
                }
              />
            );
          },
        }),
        columnHelper.display({
          id: "actions",
          header: "",
          cell: ({ row }) => (
            <ActionButtons
              user={row.original}
              onQR={() => {
                setQRCode(row.original.links);
                setSubLink(row.original.subscription_url);
              }}
              onEdit={() => onEditingUser(row.original)}
            />
          ),
        }),
      ]),

    [t, filters.status, setQRCode, setSubLink, onEditingUser],
  );

  return (
    <div id="users-table">
      <DataTable
        data={users}
        columns={columns}
        getRowId={(user) => user.username}
        sortDescriptor={sortDescriptor}
        onSortChange={(descriptor) => onFilterChange({ sort: descriptorToSort(descriptor) })}
        onRowAction={(key) => {
          const user = users.find((u) => u.username === key);
          if (user) onEditingUser(user);
        }}
        renderEmptyState={() => (
          <EmptyState
            message={isFiltered ? t("usersTable.noUserMatched") : t("usersTable.noUser")}
            action={
              isFiltered ? undefined : { label: t("createUser"), onPress: () => onCreateUser(true) }
            }
          />
        )}
        cellClassName={cellClasses}
        headerCellClassName={{ actions: "text-end" }}
        rowHeaderId="username"
        ariaLabel="Users"
        minWidthClass="min-w-180"
      />
      <Pagination
        page={(filters.offset || 0) / (filters.limit || 1)}
        pageCount={Math.ceil(total / (filters.limit || 1))}
        onPageChange={(nextPage) =>
          onFilterChange({ offset: nextPage * (filters.limit as number) })
        }
        perPage={filters.limit as number}
        perPageOptions={[10, 20, 30]}
        onPerPageChange={(nextLimit) => {
          onFilterChange({ limit: nextLimit });
          setUsersPerPageLimitSize(String(nextLimit));
        }}
      />
    </div>
  );
};

const cellClasses: Record<string, string> = {
  username: "min-w-[140px]",
  status: "min-w-[150px]",
  used_traffic: "min-w-[230px]",
  actions: "min-w-[180px] text-end",
};

type ActionButtonsProps = {
  user: User;
  onQR: () => void;
  onEdit: () => void;
};

const ActionButtons: FC<ActionButtonsProps> = ({ user, onQR, onEdit }) => {
  const { t } = useTranslation();

  const proxyLinks = user.links.join("\r\n");
  const [copied, setCopied] = useState<number | null>(null);

  useEffect(() => {
    if (copied !== null) {
      const timer = setTimeout(() => setCopied(null), 1000);
      return () => clearTimeout(timer);
    }
  }, [copied]);

  const copy = (kind: number, text: string) => {
    const absolute = text.startsWith("/") ? window.location.origin + text : text;
    void copyText(absolute).then(() => setCopied(kind));
  };

  return (
    <div className="flex justify-end gap-1">
      <Tooltip>
        <Tooltip.Trigger aria-label={t("usersTable.copyLink")}>
          <Button
            isIconOnly
            size="sm"
            variant="ghost"
            onPress={() => copy(0, user.subscription_url)}
          >
            {copied === 0 ? <CheckIcon className="size-4" /> : <LinkIcon className="size-4" />}
          </Button>
        </Tooltip.Trigger>
        <Tooltip.Content>
          {copied === 0 ? t("usersTable.copied") : t("usersTable.copyLink")}
        </Tooltip.Content>
      </Tooltip>
      <Tooltip>
        <Tooltip.Trigger aria-label={t("usersTable.copyConfigs")}>
          <Button isIconOnly size="sm" variant="ghost" onPress={() => copy(1, proxyLinks)}>
            {copied === 1 ? <CheckIcon className="size-4" /> : <ClipboardIcon className="size-4" />}
          </Button>
        </Tooltip.Trigger>
        <Tooltip.Content>
          {copied === 1 ? t("usersTable.copied") : t("usersTable.copyConfigs")}
        </Tooltip.Content>
      </Tooltip>
      <Tooltip>
        <Tooltip.Trigger aria-label="QR Code">
          <Button isIconOnly size="sm" variant="ghost" onPress={onQR}>
            <QrCodeIcon className="size-4" />
          </Button>
        </Tooltip.Trigger>
        <Tooltip.Content>QR Code</Tooltip.Content>
      </Tooltip>
      <Tooltip>
        <Tooltip.Trigger aria-label={t("userDialog.editUser")}>
          <Button isIconOnly size="sm" variant="ghost" onPress={onEdit}>
            <PencilSquareIcon className="size-4" />
          </Button>
        </Tooltip.Trigger>
        <Tooltip.Content>{t("userDialog.editUser")}</Tooltip.Content>
      </Tooltip>
    </div>
  );
};
