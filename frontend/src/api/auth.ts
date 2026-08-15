import { post, get } from "./client";
import type { ApiResponse, LoginRequest, PasswordChangeRequest, TokenResponse, UserProfile } from "../types";

export async function login(data: LoginRequest): Promise<TokenResponse> {
  const response = await post<ApiResponse<TokenResponse>>("/auth/login", data);
  return response.data;
}

export async function refreshToken(refresh_token: string): Promise<TokenResponse> {
  const response = await post<ApiResponse<TokenResponse>>("/auth/refresh", { refresh_token });
  return response.data;
}

export async function getProfile(): Promise<UserProfile> {
  const response = await get<ApiResponse<UserProfile>>("/auth/me");
  return response.data;
}

export async function changePassword(data: PasswordChangeRequest): Promise<void> {
  await post<ApiResponse<null>>("/auth/change-password", data);
}
