import { fetchJson, postJson, type ApiResult } from "@/shared/api/client";
import type { PersonalProfile } from "@/domain/personal/model/profile";

export function loadPersonalProfile(): Promise<ApiResult<PersonalProfile>> {
  return fetchJson<PersonalProfile>("/api/personal");
}

export function savePersonalProfile(profile: PersonalProfile): Promise<ApiResult<PersonalProfile>> {
  return postJson<PersonalProfile>("/api/personal/save", profile);
}

export function uploadPhoto(file: File): Promise<ApiResult<{ status: string; profile_picture_path: string }>> {
  const body = new FormData();
  body.set("photo", file);
  return fetchJson("/api/photo/upload", { method: "POST", body });
}

export function deleteRole(roleId: string): Promise<ApiResult<PersonalProfile>> {
  return postJson<PersonalProfile>("/api/role/delete", { role_id: roleId });
}

export type NewRolePayload = {
  title_official: string;
  company_name: string;
  period_start: string;
  period_end: string | null;
  location: string | null;
};

export function createRole(payload: NewRolePayload): Promise<ApiResult<PersonalProfile>> {
  return postJson<PersonalProfile>("/api/role/create", payload);
}
