import { fetchJson, postJson, type ApiResult } from "@/shared/api/client";
import type { RoleEntry } from "@/domain/qualification/model/role";

export function loadRoleCatalog(): Promise<ApiResult<{ role_list: RoleEntry[] }>> {
  return fetchJson<{ role_list: RoleEntry[] }>("/api/role");
}

export function saveRoleCatalog(roleList: RoleEntry[]): Promise<ApiResult<{ role_list: RoleEntry[] }>> {
  return postJson<{ role_list: RoleEntry[] }>("/api/role/save", { role_list: roleList });
}
