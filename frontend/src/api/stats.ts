import { get } from "./client";
import type { ApiResponse, PublicStats } from "../types";

export async function getPublicStats(): Promise<PublicStats> {
  const response = await get<ApiResponse<PublicStats>>("/stats/public");
  return response.data;
}
