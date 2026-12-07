import { fetchJson, type ApiResult } from "@/shared/api/client";
import { readProblem } from "@/shared/error/problem";
import { loadRequestPreviewToken } from "@/shared/api/preview-token";
import type { ApplicationEntry } from "@/domain/application/model/application";
import type { Composition, CompositionBody } from "@/domain/application/model/composition";

export function loadApplicationList(): Promise<ApiResult<{ application_list: ApplicationEntry[] }>> {
  return fetchJson<{ application_list: ApplicationEntry[] }>("/api/application");
}

export function loadCvToken(): Promise<ApiResult<{ token: string }>> {
  return fetchJson<{ token: string }>("/api/cv-token");
}

export async function loadComposition(applicationId: string): Promise<ApiResult<Composition>> {
  const previewToken = await loadRequestPreviewToken();
  return fetchJson<Composition>(`/api/cv/${applicationId}?t=${encodeURIComponent(previewToken)}`);
}

/** Kompozycja podglądu: dane osobowe z profilu i atrapa treści agenta, bez aplikacji. */
export async function loadPreviewComposition(): Promise<ApiResult<CompositionBody>> {
  const previewToken = await loadRequestPreviewToken();
  return fetchJson<CompositionBody>(`/api/cv-preview?t=${encodeURIComponent(previewToken)}`);
}

/** PDF to binaria, nie JSON: osobna ścieżka transportu, ten sam kształt błędu. */
async function loadPdfBlob(path: string): Promise<ApiResult<Blob>> {
  const response = await fetch(path, { method: "POST" });

  if (!response.ok) {
    return { ok: false, problem: await readProblem(response) };
  }

  return { ok: true, data: await response.blob() };
}

export function loadApplicationPdf(applicationId: string): Promise<ApiResult<Blob>> {
  return loadPdfBlob(`/api/pdf/${applicationId}`);
}

export function loadPreviewPdf(): Promise<ApiResult<Blob>> {
  return loadPdfBlob("/api/pdf-preview");
}
