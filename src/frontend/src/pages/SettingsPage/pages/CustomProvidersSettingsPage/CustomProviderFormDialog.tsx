import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import type {
  CustomProvider,
  CustomProviderProtocol,
} from "@/controllers/API/queries/extensions/use-custom-providers";

export type CustomProviderFormValues = {
  display_name: string;
  base_url: string;
  auth_header_name: string;
  protocol: CustomProviderProtocol;
};

const DEFAULT_PROTOCOL: CustomProviderProtocol = "openai_compatible";

const emptyForm: CustomProviderFormValues = {
  display_name: "",
  base_url: "",
  auth_header_name: "",
  protocol: DEFAULT_PROTOCOL,
};

export default function CustomProviderFormDialog({
  open,
  onOpenChange,
  initial,
  onSubmit,
  isSubmitting,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  initial?: CustomProvider | null;
  onSubmit: (values: CustomProviderFormValues) => void;
  isSubmitting?: boolean;
}) {
  const { t } = useTranslation();
  const [form, setForm] = useState<CustomProviderFormValues>(emptyForm);

  useEffect(() => {
    if (!open) {
      return;
    }
    if (initial) {
      setForm({
        display_name: initial.display_name,
        base_url: initial.base_url ?? "",
        auth_header_name: initial.auth_header_name ?? "",
        protocol: initial.protocol ?? DEFAULT_PROTOCOL,
      });
    } else {
      setForm(emptyForm);
    }
  }, [open, initial]);

  const title = initial
    ? t("settings.customProviders.editTitle")
    : t("settings.customProviders.addTitle");

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>{title}</DialogTitle>
        </DialogHeader>
        <div className="flex flex-col gap-4 py-2">
          <div className="flex flex-col gap-2">
            <Label htmlFor="custom-provider-display-name">
              {t("settings.customProviders.displayName")}
            </Label>
            <Input
              id="custom-provider-display-name"
              data-testid="custom-provider-display-name"
              value={form.display_name}
              onChange={(event) =>
                setForm((prev) => ({
                  ...prev,
                  display_name: event.target.value,
                }))
              }
            />
          </div>
          <div className="flex flex-col gap-2">
            <Label htmlFor="custom-provider-protocol">
              {t("settings.customProviders.protocol")}
            </Label>
            <Select
              value={form.protocol}
              onValueChange={(value: CustomProviderProtocol) =>
                setForm((prev) => ({ ...prev, protocol: value }))
              }
            >
              <SelectTrigger
                data-testid="custom-provider-protocol"
                id="custom-provider-protocol"
              >
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="openai_compatible">
                  {t("settings.customProviders.protocolOpenAI")}
                </SelectItem>
                <SelectItem value="claude_compatible">
                  {t("settings.customProviders.protocolClaude")}
                </SelectItem>
              </SelectContent>
            </Select>
            <p className="text-sm text-muted-foreground">
              {t("settings.customProviders.protocolHint")}
            </p>
          </div>
          <div className="flex flex-col gap-2">
            <Label htmlFor="custom-provider-base-url">
              {t("settings.customProviders.baseUrl")}
            </Label>
            <Input
              id="custom-provider-base-url"
              data-testid="custom-provider-base-url"
              placeholder="https://api.example.com/v1"
              value={form.base_url}
              onChange={(event) =>
                setForm((prev) => ({ ...prev, base_url: event.target.value }))
              }
            />
          </div>
          <div className="flex flex-col gap-2">
            <Label htmlFor="custom-provider-auth-header">
              {t("settings.customProviders.authHeader")}
            </Label>
            <Input
              id="custom-provider-auth-header"
              data-testid="custom-provider-auth-header"
              placeholder="Authorization"
              value={form.auth_header_name}
              onChange={(event) =>
                setForm((prev) => ({
                  ...prev,
                  auth_header_name: event.target.value,
                }))
              }
            />
          </div>
          <p className="text-sm text-muted-foreground">
            {t("settings.customProviders.credentialsNote")}
          </p>
        </div>
        <DialogFooter>
          <Button variant="outline" onClick={() => onOpenChange(false)}>
            {t("modal.cancelButton")}
          </Button>
          <Button
            data-testid="custom-provider-form-submit"
            disabled={!form.display_name.trim() || isSubmitting}
            onClick={() => onSubmit(form)}
          >
            {initial
              ? t("modal.saveButton")
              : t("settings.customProviders.addButton")}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
