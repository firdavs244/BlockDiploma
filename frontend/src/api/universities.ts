import { get, post, patch } from "./client";
import type {
  ApiResponse,
  University,
  UniversityCreateRequest,
  UniversityUpdateRequest,
  PaginationMeta,
} from "../types";

interface ListUniversitiesParams {
  page?: number;
  size?: number;
  active_only?: boolean;
  search?: string;
}

export async function listUniversities(
  params: ListUniversitiesParams = {}
): Promise<{ data: University[]; meta: PaginationMeta }> {
  const query = new URLSearchParams();
  if (params.page) query.set("page", String(params.page));
  if (params.size) query.set("size", String(params.size));
  if (params.active_only !== undefined) query.set("active_only", String(params.active_only));
  if (params.search) query.set("search", params.search);
  const qs = query.toString();
  const response = await get<ApiResponse<University[]>>(`/universities${qs ? `?${qs}` : ""}`);
  return { data: response.data, meta: response.meta ?? { page: 1, size: 20, total: 0, pages: 0 } };
}

export async function getUniversity(id: string): Promise<University> {
  const response = await get<ApiResponse<University>>(`/universities/${id}`);
  return response.data;
}

export async function createUniversity(data: UniversityCreateRequest): Promise<University> {
  const response = await post<ApiResponse<University>>("/universities", data);
  return response.data;
}

export async function updateUniversity(id: string, data: UniversityUpdateRequest): Promise<University> {
  const response = await patch<ApiResponse<University>>(`/universities/${id}`, data);
  return response.data;
}

export async function deactivateUniversity(id: string): Promise<University> {
  const response = await post<ApiResponse<University>>(`/universities/${id}/deactivate`);
  return response.data;
}

export async function reactivateUniversity(id: string): Promise<University> {
  const response = await post<ApiResponse<University>>(`/universities/${id}/reactivate`);
  return response.data;
}
