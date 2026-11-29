import { Button, Link } from "@heroui/react";
import {
  ArrowLeftEndOnRectangleIcon,
  ArrowUpCircleIcon,
  ChartPieIcon,
  CheckCircleIcon,
  Cog6ToothIcon,
  DocumentMinusIcon,
  HomeIcon,
  LinkIcon,
  MoonIcon,
  SquaresPlusIcon,
  SunIcon,
} from "@heroicons/react/24/outline";
import { Link as RouterLink, useMatchRoute } from "@tanstack/react-router";
import { useAdmin } from "@/api/auth";
import { useLatestRelease, useSystemVersion } from "@/api/system";
import { compareVersions } from "@/lib/version";
import { Language } from "@/layout/Language";
import { usePanelActions } from "@/layout/usePanelActions";
import { VantrayLogo } from "@/ui/VantrayLogo";
import { useTheme } from "@/stores/theme";
import { useTranslation } from "react-i18next";
import type { FC } from "react";

type ActionRowProps = {
  icon: typeof HomeIcon;
  label: string;
  onPress: () => void;
};

const ActionRow: FC<ActionRowProps> = ({ icon: Icon, label, onPress }) => (
  <Button
    variant="ghost"
    className="w-full justify-start gap-2.5 px-2 py-1.5 text-sm"
    onPress={onPress}
  >
    <Icon className="size-4 shrink-0" />
    {label}
  </Button>
);

export const Sidebar: FC = () => {
  const { t } = useTranslation();
  const version = useSystemVersion();
  const latestRelease = useLatestRelease();
  const { admin, isAdminPending, isAdminSuccess } = useAdmin();
  const isSudo = !isAdminPending && isAdminSuccess && admin.is_sudo;
  const actions = usePanelActions();
  const { colorMode, toggleColorMode } = useTheme();
  const matchRoute = useMatchRoute();
  const isDashboardActive = Boolean(matchRoute({ to: "/", fuzzy: false }));

  const release = latestRelease.data;
  const hasUpdate = !!version && !!release && compareVersions(release.tag_name, version) > 0;

  return (
    <aside className="hidden w-60 shrink-0 flex-col border-e border-separator px-3 py-4 md:flex">
      <div className="flex items-center gap-2.5 px-2 pt-1">
        <VantrayLogo className="size-10 shrink-0" />
        <div className="flex min-w-0 flex-col">
          <span className="text-base font-semibold text-foreground">Vantray</span>
          <span className="flex items-center gap-1 text-xs">
            {version && <span className="text-muted">v{version}</span>}
            {version && release && <span className="text-muted">·</span>}
            {release && !hasUpdate && (
              <span className="flex items-center gap-0.5 whitespace-nowrap text-[10px] text-success">
                <CheckCircleIcon className="size-2.5" />
                {t("sidebar.upToDate")}
              </span>
            )}
            {hasUpdate && release && (
              <Link
                href={release.html_url}
                target="_blank"
                className="flex items-center gap-0.5 whitespace-nowrap text-[10px] text-accent"
              >
                <ArrowUpCircleIcon className="size-2.5" />
                {t("sidebar.updateAvailable")}
              </Link>
            )}
          </span>
        </div>
      </div>

      <nav className="mt-6 flex flex-col gap-1">
        <RouterLink
          to="/"
          className={`flex items-center gap-2.5 rounded-md px-2 py-1.5 text-sm focus-visible:outline-2 focus-visible:outline-accent ${
            isDashboardActive
              ? "bg-surface font-medium text-foreground"
              : "text-muted hover:bg-surface hover:text-foreground"
          }`}
        >
          <HomeIcon className="size-4 shrink-0" />
          {t("sidebar.dashboard")}
        </RouterLink>
      </nav>

      {isSudo && (
        <div className="mt-4 flex flex-col gap-1 border-t border-separator pt-4">
          <ActionRow icon={LinkIcon} label={t("header.hostSettings")} onPress={actions.hosts} />
          <ActionRow
            icon={SquaresPlusIcon}
            label={t("header.nodeSettings")}
            onPress={actions.nodes}
          />
          <ActionRow
            icon={ChartPieIcon}
            label={t("header.nodesUsage")}
            onPress={actions.nodesUsage}
          />
          <ActionRow
            icon={DocumentMinusIcon}
            label={t("resetAllUsage")}
            onPress={actions.resetAllUsage}
          />
          <ActionRow icon={Cog6ToothIcon} label={t("core.title")} onPress={actions.core} />
        </div>
      )}

      <div className="mt-auto flex flex-col gap-3 border-t border-separator pt-4">
        <div className="flex items-center gap-2">
          <Button
            isIconOnly
            size="sm"
            variant="outline"
            aria-label="switch theme"
            onPress={toggleColorMode}
          >
            {colorMode === "light" ? (
              <MoonIcon className="size-4" />
            ) : (
              <SunIcon className="size-4" />
            )}
          </Button>
          <Language />
        </div>
        <ActionRow
          icon={ArrowLeftEndOnRectangleIcon}
          label={t("header.logout")}
          onPress={actions.logout}
        />
      </div>
    </aside>
  );
};
