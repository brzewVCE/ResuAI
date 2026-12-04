import { fetchJson, type ApiResult } from "@/shared/api/client";

/** Token podglądu: jeden dla CV i zdjęcia profilowego, bo oba leżą za tą samą granicą. */
export function loadPreviewToken(): Promise<ApiResult<{ token: string }>> {
  return fetchJson<{ token: string }>("/api/cv-token");
}
