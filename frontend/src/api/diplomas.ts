import { get, post, patch } from "./client";
import type {
  ApiResponse,
  BatchCreateResult,
  Diploma,
  DiplomaCreateRequest,
  DiplomaUpdateRequest,
  DiplomaVersion,
  DiplomaStatus,
  PaginationMeta,
  QRData,
} from "../types";

interface ListDiplomasParams {
  page?: number;
  size?: number;
  status?: DiplomaStatus;
  search?: string;
  university_id?: string;
  degree?: string;
  year?: number;
}

export async function listDiplomas(
  params: ListDiplomasParams
): Promise<{ data: Diploma[]; meta: PaginationMeta }> {
  const query = new URLSearchParams();
  if (params.page) query.set("page", String(params.page));
  if (params.size) query.set("size", String(params.size));
  if (params.status) query.set("status", params.status);
  if (params.search) query.set("search", params.search);
  if (params.university_id) query.set("university_id", params.university_id);
  if (params.degree) query.set("degree", params.degree);
  if (params.year) query.set("year", String(params.year));
  const qs = query.toString();
  const response = await get<ApiResponse<Diploma[]>>(`/diplomas${qs ? `?${qs}` : ""}`);
  return { data: response.data, meta: response.meta ?? { page: 1, size: 20, total: 0, pages: 0 } };
}

export async function getDiploma(id: string): Promise<Diploma> {
  const response = await get<ApiResponse<Diploma>>(`/diplomas/${id}`);
  return response.data;
}

export async function createDiploma(data: DiplomaCreateRequest): Promise<Diploma> {
  const response = await post<ApiResponse<Diploma>>("/diplomas", data);
  return response.data;
}

export async function updateDiploma(id: string, data: DiplomaUpdateRequest): Promise<Diploma> {
  const response = await patch<ApiResponse<Diploma>>(`/diplomas/${id}`, data);
  return response.data;
}

export async function revokeDiploma(id: string, reason: string): Promise<Diploma> {
  const response = await post<ApiResponse<Diploma>>(`/diplomas/${id}/revoke`, { reason });
  return response.data;
}

export async function getDiplomaHistory(id: string): Promise<DiplomaVersion[]> {
  const response = await get<ApiResponse<DiplomaVersion[]>>(`/diplomas/${id}/history`);
  return response.data;
}

export async function getDiplomaQR(id: string): Promise<QRData> {
  const response = await get<ApiResponse<QRData>>(`/diplomas/${id}/qr`);
  return response.data;
}

export async function batchCreateDiplomas(
  diplomas: DiplomaCreateRequest[]
): Promise<BatchCreateResult> {
  const response = await post<ApiResponse<BatchCreateResult>>("/diplomas/batch", { diplomas });
  return response.data;
}

export async function exportDiplomasJSON(): Promise<Diploma[]> {
  const response = await get<Diploma[]>("/diplomas/export/json");
  return response;
}

export async function downloadCertificate(id: string): Promise<void> {
  const token = localStorage.getItem("blockdiploma_access_token");
  const res = await fetch(`/api/v1/diplomas/${id}/certificate`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });
  if (!res.ok) throw new Error("Failed to download certificate");
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `certificate_${id}.pdf`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}
