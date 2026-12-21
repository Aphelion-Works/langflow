import { useState } from "react";
import { useTranslation } from "react-i18next";
import ForwardedIconComponent from "@/components/common/genericIconComponent";
import { Button } from "@/components/ui/button";
import { Loading } from "@/components/ui/loading";
import { getAxiosErrorDetail } from "@/controllers/API/helpers/get-axios-error-message";
import {
  type CustomProvider,
  useCreateCustomProvider,
  useDeleteCustomProvider,
  useGetCustomProviders,
  useSaveCustomProviders,
  useUpdateCustomProvider,
} from "@/controllers/API/queries/extensions/use-custom-providers";
import DeleteConfirmationModal from "@/modals/deleteConfirmationModal";
import SettingsPageHeader from "@/pages/SettingsPage/components/SettingsPageHeader";
import useAlertStore from "@/stores/alertStore";
import CustomProviderFormDialog, {
  type CustomProviderFormValues,
} from "./CustomProviderFormDialog";

export default function CustomProvidersSettingsPage(): JSX.Element {
  const { t } = useTranslation();
  const setErrorData = useAlertStore((state) => state.setErrorData);
  const setSuccessData = useAlertStore((state) => state.setSuccessData);
  const { data, isLoading } = useGetCustomProviders();
  const { mutate: createProvider, isPending: isCreating } =
    useCreateCustomProvider();
  const { mutate: updateProvider, isPending: isUpdating } =
    useUpdateCustomProvider();
  const { mutate: deleteProvider, isPending: isDeleting } =
    useDeleteCustomProvider();
  const { mutate: saveProviders, isPending: isSaving } =
    useSaveCustomProviders();

  const [formOpen, setFormOpen] = useState(false);
  const [editing, setEditing] = useState<CustomProvider | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<CustomProvider | null>(null);

  const providers = data?.providers ?? [];
  const isApplying = isCreating || isUpdating || isDeleting || isSaving;

  const applyRegistry = (
    successTitle: string,
    onApplied?: () => void,
  ): void => {
    saveProviders(undefined, {
      onSuccess: (result) => {
        onApplied?.();
        setSuccessData({
          title: successTitle,
          list: result.message ? [result.message] : undefined,
        });
      },
      onError: (error) => {
        setErrorData({
          title: t("settings.customProviders.errorTitle"),
          list: [getAxiosErrorDetail(error)],
        });
      },
    });
  };

  const handleFormSubmit = (values: CustomProviderFormValues) => {
    const payload = {
      display_name: values.display_name.trim(),
      base_url: values.base_url.trim() || null,
      auth_header_name: values.auth_header_name.trim() || null,
      protocol: values.protocol,
    };
    const onError = (error: unknown) => {
      setErrorData({
        title: t("settings.customProviders.errorTitle"),
        list: [getAxiosErrorDetail(error)],
      });
    };

    if (editing) {
      updateProvider(
        { providerId: editing.id, ...payload },
        {
          onSuccess: () => {
            applyRegistry(t("settings.customProviders.updated"), () => {
              setFormOpen(false);
              setEditing(null);
            });
          },
          onError,
        },
      );
      return;
    }

    createProvider(payload, {
      onSuccess: () => {
        applyRegistry(t("settings.customProviders.created"), () => {
          setFormOpen(false);
        });
      },
      onError,
    });
  };

  const openCreate = () => {
    setEditing(null);
    setFormOpen(true);
  };

  const openEdit = (provider: CustomProvider) => {
    setEditing(provider);
    setFormOpen(true);
  };

  if (isLoading) {
    return (
      <div className="flex w-full flex-col gap-6">
        <SettingsPageHeader
          description={t("settings.customProviders.pageDescription")}
          title={t("settings.customProviders.pageTitle")}
        />
        <div className="flex h-48 items-center justify-center rounded-lg border bg-background">
          <Loading />
        </div>
      </div>
    );
  }

  return (
    <div className="flex w-full flex-col gap-6">
      <SettingsPageHeader
        description={t("settings.customProviders.pageDescription")}
        title={t("settings.customProviders.pageTitle")}
      >
        <Button
          data-testid="custom-providers-add"
          disabled={isApplying}
          onClick={openCreate}
          type="button"
        >
          <ForwardedIconComponent className="mr-2 h-4 w-4" name="Plus" />
          {t("settings.customProviders.addButton")}
        </Button>
      </SettingsPageHeader>

      {data?.pending_restart ? (
        <div
          className="rounded-lg border border-warning bg-muted/50 px-4 py-3 text-sm text-foreground"
          role="status"
        >
          {t("settings.customProviders.pendingRestart")}
        </div>
      ) : null}

      <div className="rounded-lg border bg-background shadow-sm">
        {providers.length === 0 ? (
          <div className="flex flex-col items-center justify-center gap-2 px-6 py-12 text-center">
            <ForwardedIconComponent
              className="h-10 w-10 text-muted-foreground"
              name="Plug"
            />
            <p className="text-sm font-medium">
              {t("settings.customProviders.emptyTitle")}
            </p>
            <p className="max-w-md text-sm text-muted-foreground">
              {t("settings.customProviders.emptyDescription")}
            </p>
            <Button
              className="mt-2"
              disabled={isApplying}
              onClick={openCreate}
              type="button"
            >
              {t("settings.customProviders.addButton")}
            </Button>
          </div>
        ) : (
          <ul className="flex list-none flex-col gap-0 divide-y p-0">
            {providers.map((provider) => (
              <li
                key={provider.id}
                className="flex flex-wrap items-start justify-between gap-3 px-4 py-3"
              >
                <div className="flex min-w-0 flex-1 flex-col gap-1">
                  <span className="text-sm font-medium">
                    {provider.display_name}
                  </span>
                  <span className="text-xs text-muted-foreground">
                    {t("settings.customProviders.metaLine", {
                      id: provider.id,
                      canonical: provider.canonical_name,
                    })}
                  </span>
                  <span className="text-xs text-muted-foreground">
                    {t("settings.customProviders.protocolLine", {
                      protocol:
                        provider.protocol === "claude_compatible"
                          ? t("settings.customProviders.protocolClaude")
                          : t("settings.customProviders.protocolOpenAI"),
                    })}
                  </span>
                  {provider.base_url ? (
                    <code className="break-all text-xs text-muted-foreground">
                      {provider.base_url}
                    </code>
                  ) : (
                    <span className="text-xs text-muted-foreground">
                      {t("settings.customProviders.noBaseUrl")}
                    </span>
                  )}
                  <span className="text-xs text-muted-foreground">
                    {t("settings.customProviders.variableKeys", {
                      base: provider.base_url_variable,
                      key: provider.api_key_variable,
                    })}
                  </span>
                </div>
                <div className="flex shrink-0 items-center gap-2">
                  <Button
                    data-testid={`custom-provider-edit-${provider.id}`}
                    disabled={isApplying}
                    onClick={() => openEdit(provider)}
                    size="sm"
                    type="button"
                    variant="ghost"
                  >
                    <ForwardedIconComponent
                      className="mr-1 h-4 w-4"
                      name="SquarePen"
                    />
                    {t("mcp.servers.editMenuItem")}
                  </Button>
                  <Button
                    className="text-destructive hover:text-destructive"
                    data-testid={`custom-provider-delete-${provider.id}`}
                    disabled={isApplying}
                    onClick={() => setDeleteTarget(provider)}
                    size="sm"
                    type="button"
                    variant="ghost"
                  >
                    <ForwardedIconComponent
                      className="mr-1 h-4 w-4"
                      name="Trash2"
                    />
                    {t("mcp.servers.deleteMenuItem")}
                  </Button>
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>

      <CustomProviderFormDialog
        initial={editing}
        isSubmitting={isCreating || isUpdating || isSaving}
        onOpenChange={(open) => {
          setFormOpen(open);
          if (!open) {
            setEditing(null);
          }
        }}
        onSubmit={handleFormSubmit}
        open={formOpen}
      />

      <DeleteConfirmationModal
        description={t("settings.customProviders.deleteDescription", {
          name: deleteTarget?.display_name ?? "",
        })}
        note={t("settings.customProviders.deleteNote")}
        onConfirm={() => {
          if (!deleteTarget) {
            return;
          }
          deleteProvider(
            { providerId: deleteTarget.id },
            {
              onSuccess: () => {
                applyRegistry(t("settings.customProviders.deleted"), () => {
                  setDeleteTarget(null);
                });
              },
              onError: (error) => {
                setErrorData({
                  title: t("settings.customProviders.errorTitle"),
                  list: [getAxiosErrorDetail(error)],
                });
              },
            },
          );
        }}
        open={Boolean(deleteTarget)}
        setOpen={(open) => {
          if (!open) {
            setDeleteTarget(null);
          }
        }}
      />
    </div>
  );
}
