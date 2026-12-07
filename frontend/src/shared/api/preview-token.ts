import { fetchJson, type ApiResult } from "@/shared/api/client";

/** Token podglądu: jeden dla CV i zdjęcia profilowego, bo oba leżą za tą samą granicą. */
export function loadPreviewToken(): Promise<ApiResult<{ token: string }>> {
  return fetchJson<{ token: string }>("/api/cv-token");
}

/** Token do zapytania: z linku agenta, a gdy adres go nie ma — z sesji konsoli. */
export async function loadRequestPreviewToken(): Promise<string> {
  const tokenFromUrl = new URLSearchParams(window.location.search).get("t") ?? "";
  if (tokenFromUrl !== "") {
    return tokenFromUrl;
  }

  const result = await loadPreviewToken();
  return result.ok ? result.data.token : "";
}
