import type {
  useMutationFunctionType,
  useQueryFunctionType,
} from "@/types/api";
import { api } from "../../api";
import { getURL } from "../../helpers/constants";
import { UseRequestProcessor } from "../../services/request-processor";

export type CustomProviderProtocol =
  | "openai_compatible"
  | "claude_compatible";

export interface CustomProvider {
  id: string;
  canonical_name: string;
  display_name: string;
  kind: string;
  base_url_variable: string;
  api_key_variable: string;
  base_url?: string | null;
  auth_header_name?: string | null;
  protocol?: CustomProviderProtocol | null;
  capabilities: {
    chat: boolean;
    tool_calling: boolean;
    embeddings: boolean;
  };
}

export interface CustomProvidersResponse {
  providers: CustomProvider[];
  pending_restart: boolean;
  current_version: string | null;
  last_installed_version: string | null;
}

const baseUrl = () => `${getURL("EXTENSIONS")}/custom-providers`;
export const customProvidersQueryKey = ["customProviders"] as const;

export const useGetCustomProviders: useQueryFunctionType<
  undefined,
  CustomProvidersResponse
> = (_params, options) => {
  const { query } = UseRequestProcessor();
  return query(
    customProvidersQueryKey,
    async () => {
      const { data } = await api.get<CustomProvidersResponse>(baseUrl());
      return data;
    },
    options,
  );
};

export type CustomProviderCreatePayload = {
  display_name: string;
  base_url?: string | null;
  auth_header_name?: string | null;
  protocol?: CustomProviderProtocol | null;
};

export type CustomProviderUpdatePayload = {
  providerId: string;
  display_name?: string;
  base_url?: string | null;
  auth_header_name?: string | null;
  protocol?: CustomProviderProtocol | null;
};

export const useCreateCustomProvider: useMutationFunctionType<
  CustomProviderCreatePayload,
  CustomProvider
> = (options) => {
  const { mutate, queryClient } = UseRequestProcessor();
  return mutate(
    async (payload) => {
      const { data } = await api.post<CustomProvider>(baseUrl(), payload);
      return data;
    },
    {
      onSuccess: async () => {
        await queryClient.invalidateQueries({
          queryKey: customProvidersQueryKey,
        });
      },
      ...options,
    },
  );
};

export const useUpdateCustomProvider: useMutationFunctionType<
  CustomProviderUpdatePayload,
  CustomProvider
> = (options) => {
  const { mutate, queryClient } = UseRequestProcessor();
  return mutate(
    async ({ providerId, ...body }) => {
      const { data } = await api.patch<CustomProvider>(
        `${baseUrl()}/${encodeURIComponent(providerId)}`,
        body,
      );
      return data;
    },
    {
      onSuccess: async () => {
        await queryClient.invalidateQueries({
          queryKey: customProvidersQueryKey,
        });
      },
      ...options,
    },
  );
};

export const useDeleteCustomProvider: useMutationFunctionType<
  { providerId: string },
  void
> = (options) => {
  const { mutate, queryClient } = UseRequestProcessor();
  return mutate(
    async ({ providerId }) => {
      await api.delete(`${baseUrl()}/${encodeURIComponent(providerId)}`);
    },
    {
      onSuccess: async () => {
        await queryClient.invalidateQueries({
          queryKey: customProvidersQueryKey,
        });
      },
      ...options,
    },
  );
};

export const useSaveCustomProviders: useMutationFunctionType<
  undefined,
  { message: string }
> = (options) => {
  const { mutate, queryClient } = UseRequestProcessor();
  return mutate(
    async () => {
      const { data } = await api.post<{ message: string }>(`${baseUrl()}/save`);
      return data;
    },
    {
      onSuccess: async () => {
        await queryClient.invalidateQueries({
          queryKey: customProvidersQueryKey,
        });
      },
      ...options,
    },
  );
};
