import { fetchJson, postJson, type ApiResult } from "@/shared/api/client";
import type { QualificationCatalog } from "@/domain/qualification/model/qualification";

export function loadQualificationCatalog(): Promise<ApiResult<QualificationCatalog>> {
  return fetchJson<QualificationCatalog>("/api/qualification");
}

export function saveQualificationCatalog(catalog: QualificationCatalog): Promise<ApiResult<QualificationCatalog>> {
  return postJson<QualificationCatalog>("/api/qualification/save", catalog);
}
