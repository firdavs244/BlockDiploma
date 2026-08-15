import { get, post } from "./client";
import type { ApiResponse, UserProfile, CreateUserRequest } from "../types";

export async function listUsers(): Promise<UserProfile[]> {
  const response = await get<ApiResponse<UserProfile[]>>("/auth/users");
  return response.data;
}

export async function createUser(data: CreateUserRequest): Promise<UserProfile> {
  const response = await post<ApiResponse<UserProfile>>("/auth/users", data);
  return response.data;
}
