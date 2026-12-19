import { useTranslation } from "react-i18next";
import { useParams } from "react-router-dom";
import {
  type ExtensionSettingsScreen,
  useGetExtensionSettingsScreens,
} from "@/controllers/API/queries/extensions/use-get-extension-settings-screens";

function screenContent(screen: ExtensionSettingsScreen): JSX.Element {
  if (screen.kind === "external" && screen.external_href) {
    return (
      <p className="text-sm text-muted-foreground">
        <a
          className="text-accent-pink-foreground underline"
          href={screen.external_href}
          rel="noreferrer"
        >
          {screen.external_href}
        </a>
      </p>
    );
  }
  if (screen.iframe_src) {
    return (
      <iframe
        data-testid="extension-settings-iframe"
        className="h-[min(70vh,40rem)] w-full rounded-md border border-border bg-background"
        src={screen.iframe_src}
        title={screen.title}
      />
    );
  }
  return (
    <p className="text-sm text-muted-foreground">
      This extension screen is not configured.
    </p>
  );
}

export default function ExtensionSettingsScreenPage(): JSX.Element {
  const { t } = useTranslation();
  const { screenId } = useParams<{ screenId: string }>();
  const { data: screens = [], isLoading } = useGetExtensionSettingsScreens();

  const screen = screens.find((item) => item.id === screenId);

  if (isLoading) {
    return (
      <p className="text-sm text-muted-foreground">{t("common.loading")}</p>
    );
  }

  if (!screen) {
    return (
      <p className="text-sm text-muted-foreground">
        {t("settings.extensionScreen.missing")}
      </p>
    );
  }

  return (
    <div className="flex flex-col gap-4">
      <header>
        <h2 className="text-lg font-semibold">{screen.title}</h2>
      </header>
      {screenContent(screen)}
    </div>
  );
}
