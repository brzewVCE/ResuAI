import { fetchJson, type ApiResult } from "@/shared/api/client";
import type { ApplicationEntry } from "@/domain/application/model/application";

export function loadApplicationList(): Promise<ApiResult<{ application_list: ApplicationEntry[] }>> {
  return fetchJson<{ application_list: ApplicationEntry[] }>("/api/application");
}

export function loadCvToken(): Promise<ApiResult<{ token: string }>> {
  return fetchJson<{ token: string }>("/api/cv-token");
}
