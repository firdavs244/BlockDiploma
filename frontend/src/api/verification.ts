import { post, get } from "./client";
import type {
  ApiResponse,
  VerifyByNumberRequest,
  VerifyByHashRequest,
  VerificationResponse,
} from "../types";

export async function verifyByNumber(data: VerifyByNumberRequest): Promise<VerificationResponse> {
  const response = await post<ApiResponse<VerificationResponse>>("/verify/by-number", data);
  return response.data;
}

export async function verifyByHash(data: VerifyByHashRequest): Promise<VerificationResponse> {
  const response = await post<ApiResponse<VerificationResponse>>("/verify/by-hash", data);
  return response.data;
}

export async function verifyByHashGet(hash: string): Promise<VerificationResponse> {
  const response = await get<ApiResponse<VerificationResponse>>(`/verify/${hash}`);
  return response.data;
}
