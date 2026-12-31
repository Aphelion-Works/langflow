import {
  LLAMACPP_PROVIDER_NAME,
  mergeLlamaCppProviderVariables,
} from "@/constants/llamacppProviderConstants";

describe("mergeLlamaCppProviderVariables", () => {
  it("adds the base URL row when the API only returns the optional API key", () => {
    const merged = mergeLlamaCppProviderVariables(LLAMACPP_PROVIDER_NAME, [
      {
        variable_name: "llama.cpp API key",
        variable_key: "LLAMACPP_API_KEY",
        required: false,
        is_secret: true,
        is_list: false,
        options: [],
      },
    ]);

    expect(merged.map((row) => row.variable_key)).toEqual([
      "LLAMACPP_BASE_URL",
      "LLAMACPP_API_KEY",
    ]);
    expect(merged[0].options).toEqual(["http://127.0.0.1:8080/v1"]);
  });
});
