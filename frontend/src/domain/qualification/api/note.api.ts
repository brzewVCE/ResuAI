import { fetchJson, postJson, type ApiResult } from "@/shared/api/client";
import type { QualificationNote } from "@/domain/qualification/model/note";

export function loadQualificationNote(): Promise<ApiResult<QualificationNote>> {
  return fetchJson<QualificationNote>("/api/note");
}

export function saveQualificationNote(note: QualificationNote): Promise<ApiResult<QualificationNote>> {
  return postJson<QualificationNote>("/api/note/save", note);
}
