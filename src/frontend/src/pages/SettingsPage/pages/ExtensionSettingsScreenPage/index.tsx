import type { ReactNode } from "react";
import { useTranslation } from "react-i18next";
import { useParams } from "react-router-dom";
import Loading from "@/components/ui/loading";
import {
  type ExtensionSettingsScreen,
  useGetExtensionSettingsScreens,
} from "@/controllers/API/queries/extensions/use-get-extension-settings-screens";
import SettingsPageHeader from "@/pages/SettingsPage/components/SettingsPageHeader";
import AgentBackupsSettingsPage from "@/pages/SettingsPage/pages/AgentBackupsSettingsPage";
import CustomProvidersSettingsPage from "@/pages/SettingsPage/pages/CustomProvidersSettingsPage";

function ExtensionSettingsPanel({
  screen,
}: {
  screen: ExtensionSettingsScreen;
}): JSX.Element {
  const { t } = useTranslation();

  if (screen.kind === "external" && screen.external_href) {
    return (
      <div className="rounded-lg border border-border bg-muted/30 p-6">
        <p className="text-sm text-muted-foreground">
          {t("settings.extensionScreen.externalLead")}
        </p>
        <a
          className="mt-2 inline-block text-sm font-medium text-accent-pink-foreground underline underline-offset-4"
          href={screen.external_href}
          rel="noreferrer"
          target="_blank"
        >
          {screen.external_href}
        </a>
      </div>
    );
  }

  if (screen.iframe_src) {
    return (
      <div className="flex h-[calc(100vh-305px)] w-full min-h-[min(24rem,70vh)] flex-col overflow-hidden rounded-lg border bg-background">
        <iframe
          className="min-h-0 w-full flex-1 border-0 bg-background"
          data-testid="extension-settings-iframe"
          src={screen.iframe_src}
          title={screen.title}
        />
      </div>
    );
  }

  return (
    <div className="rounded-lg border border-border bg-muted/30 p-6">
      <p className="text-sm text-muted-foreground">
        {t("settings.extensionScreen.unconfigured")}
      </p>
    </div>
  );
}

function ExtensionSettingsShell({
  title,
  description,
  children,
}: {
  title: string;
  description: string;
  children: ReactNode;
}): JSX.Element {
  return (
    <div className="flex w-full flex-col gap-6">
      <SettingsPageHeader title={title} description={description} />
      {children}
    </div>
  );
}

export default function ExtensionSettingsScreenPage(): JSX.Element {
  const { t } = useTranslation();
  const { screenId } = useParams<{ screenId: string }>();
  const { data: screens = [], isLoading } = useGetExtensionSettingsScreens();

  const screen = screens.find((item) => item.id === screenId);

  if (screenId === "custom-providers" && !isLoading && screen) {
    return <CustomProvidersSettingsPage />;
  }

  if (screenId === "agent-backups" && !isLoading && screen) {
    return <AgentBackupsSettingsPage />;
  }

  if (isLoading) {
    return (
      <ExtensionSettingsShell
        description={t("settings.extensionScreen.loadingDescription")}
        title={t("common.loading")}
      >
        <div className="flex h-48 w-full items-center justify-center rounded-lg border bg-background">
          <Loading />
        </div>
      </ExtensionSettingsShell>
    );
  }

  if (!screen) {
    return (
      <ExtensionSettingsShell
        description={t("settings.extensionScreen.missingDescription")}
        title={t("settings.extensionScreen.missingTitle")}
      >
        <div className="rounded-lg border border-border bg-muted/30 p-6">
          <p className="text-sm text-muted-foreground">
            {t("settings.extensionScreen.missing")}
          </p>
        </div>
      </ExtensionSettingsShell>
    );
  }

  return (
    <ExtensionSettingsShell
      description={t("settings.extensionScreen.pageDescription", {
        title: screen.title,
      })}
      title={screen.title}
    >
      <ExtensionSettingsPanel screen={screen} />
    </ExtensionSettingsShell>
  );
}
