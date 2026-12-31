import type { ProviderVariable } from "@/constants/providerConstants";

export const LLAMACPP_PROVIDER_NAME = "llama.cpp";

export const LLAMACPP_DEFAULT_BASE_URL = "http://127.0.0.1:8080/v1";

export const LLAMACPP_BASE_URL_VARIABLE_KEY = "LLAMACPP_BASE_URL";

/** Matches ``lfx-llamacpp`` ``extension.json`` when the API mapping is incomplete. */
export const LLAMACPP_PROVIDER_VARIABLES: ProviderVariable[] = [
  {
    variable_name: "llama.cpp base URL",
    variable_key: LLAMACPP_BASE_URL_VARIABLE_KEY,
    required: true,
    is_secret: false,
    is_list: false,
    options: [LLAMACPP_DEFAULT_BASE_URL],
    combobox: true,
  },
  {
    variable_name: "llama.cpp API key",
    variable_key: "LLAMACPP_API_KEY",
    required: false,
    is_secret: true,
    is_list: false,
    options: [],
  },
];

export function mergeLlamaCppProviderVariables(
  providerName: string,
  variables: ProviderVariable[],
): ProviderVariable[] {
  if (providerName !== LLAMACPP_PROVIDER_NAME) {
    return variables;
  }
  const hasBaseUrl = variables.some(
    (variable) => variable.variable_key === LLAMACPP_BASE_URL_VARIABLE_KEY,
  );
  if (hasBaseUrl) {
    return variables;
  }
  const baseUrlVariable = LLAMACPP_PROVIDER_VARIABLES[0];
  const apiKeyVariable =
    variables.find((variable) => variable.is_secret) ??
    LLAMACPP_PROVIDER_VARIABLES[1];
  return [baseUrlVariable, apiKeyVariable];
}
