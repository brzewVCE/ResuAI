import { fetchJson, type ApiResult } from "@/shared/api/client";
import { readProblem } from "@/shared/error/problem";
import type { ApplicationEntry } from "@/domain/application/model/application";

export function loadApplicationList(): Promise<ApiResult<{ application_list: ApplicationEntry[] }>> {
  return fetchJson<{ application_list: ApplicationEntry[] }>("/api/application");
}

export function loadCvToken(): Promise<ApiResult<{ token: string }>> {
  return fetchJson<{ token: string }>("/api/cv-token");
}

/** PDF to binaria, nie JSON: osobna ścieżka transportu, ten sam kształt błędu. */
export async function loadApplicationPdf(applicationId: string): Promise<ApiResult<Blob>> {
  const response = await fetch(`/api/pdf/${applicationId}`, { method: "POST" });

  if (!response.ok) {
    return { ok: false, problem: await readProblem(response) };
  }

  return { ok: true, data: await response.blob() };
}
