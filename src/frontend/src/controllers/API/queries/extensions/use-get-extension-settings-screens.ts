import { useQueryFunctionType } from "@/types/api";
import { api } from "../../api";
import { getURL } from "../../helpers/constants";
import { UseRequestProcessor } from "../../services/request-processor";

export interface ExtensionSettingsScreen {
  id: string;
  title: string;
  icon: string;
  kind: "iframe" | "external" | "native";
  iframe_src?: string | null;
  external_href?: string | null;
  order: number;
}

export const getExtensionSettingsScreensQueryOptions = () => {
  const url = `${getURL("EXTENSIONS")}/settings-screens`;
  return {
    queryKey: ["useGetExtensionSettingsScreens"] as const,
    queryFn: async (): Promise<ExtensionSettingsScreen[]> => {
      const response = await api.get<ExtensionSettingsScreen[]>(url);
      return response.data;
    },
    staleTime: 60_000,
  };
};

export const useGetExtensionSettingsScreens: useQueryFunctionType<
  undefined,
  ExtensionSettingsScreen[]
> = (_params, options) => {
  const { query } = UseRequestProcessor();
  const { queryKey, queryFn, staleTime } =
    getExtensionSettingsScreensQueryOptions();
  return query(queryKey, queryFn, { staleTime, ...options });
};
