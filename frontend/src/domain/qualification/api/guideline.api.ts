import { fetchJson, postJson, type ApiResult } from "@/shared/api/client";
import type { Guidelines } from "@/domain/qualification/model/guideline";

export function loadGuidelines(): Promise<ApiResult<Guidelines>> {
  return fetchJson<Guidelines>("/api/guidelines");
}

export function saveGuidelines(guidelines: Guidelines): Promise<ApiResult<Guidelines>> {
  return postJson<Guidelines>("/api/guidelines/save", guidelines);
}
