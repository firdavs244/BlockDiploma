// === Enums ===
export type DiplomaStatus = "PENDING" | "ACTIVE" | "REVOKED" | "ARCHIVED";
export type UserRole = "SUPER_ADMIN" | "MINISTRY" | "UNIVERSITY_ADMIN" | "UNIVERSITY_OPERATOR";
export type Degree = "BACHELOR" | "MASTER" | "PHD" | "DSC";
export type EducationForm = "KUNDUZGI" | "SIRTQI" | "KECHKI";
export type VerificationMethod = "BY_NUMBER" | "BY_HASH" | "BY_QR";

// === API Response Wrapper ===
export interface ApiResponse<T> {
  success: boolean;
  data: T;
  meta?: PaginationMeta | null;
}

export interface ApiError {
  success: false;
  error: {
    code: string;
    message: string;
    details?: Record<string, unknown>;
  };
}

export interface PaginationMeta {
  page: number;
  size: number;
  total: number;
  pages: number;
}

// === Auth ===
export interface LoginRequest {
  email: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface UserProfile {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  university_id: string | null;
  university_name: string | null;
  is_active: boolean;
}

// === University ===
export interface University {
  id: string;
  name: string;
  code: string;
  address: string | null;
  phone: string | null;
  email: string | null;
  website: string | null;
  logo_url: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string | null;
}

// === Diploma ===
export interface Diploma {
  id: string;
  diploma_number: string;
  diploma_serial: string | null;
  student_full_name: string;
  student_full_name_en: string | null;
  student_pin: string | null;
  degree: Degree;
  education_form: EducationForm;
  speciality: string | null;
  specialization_name: string | null;
  faculty: string | null;
  graduation_year: number;
  gpa: string | null;
  status: DiplomaStatus;
  university_id: string;
  registered_by_id: string;
  blockchain_tx_hash: string | null;
  blockchain_diploma_hash: string | null;
  ipfs_hash: string | null;
  revocation_reason: string | null;
  created_at: string;
  updated_at: string | null;
}

// === Verification ===
export interface VerifyByNumberRequest {
  diploma_number: string;
  university_code: string;
}

export interface VerifyByHashRequest {
  diploma_hash: string;
}

export interface BlockchainInfo {
  tx_hash: string | null;
  issued_at: string | null;
  ipfs_hash: string | null;
  version: number | null;
}

export interface VerificationResponse {
  found: boolean;
  is_revoked: boolean;
  diploma: Diploma | null;
  blockchain: BlockchainInfo | null;
  verified_at: string;
}

// === Stats ===
export interface PublicStats {
  total_diplomas: number;
  total_universities: number;
  total_verifications_today: number;
}

// === QR ===
export interface QRData {
  verification_url: string;
  diploma_hash: string;
  diploma_number: string;
}

// === Diploma Requests ===
export interface DiplomaCreateRequest {
  diploma_number: string;
  diploma_serial?: string;
  student_full_name: string;
  student_full_name_en?: string;
  student_pin?: string;
  degree: Degree;
  education_form: EducationForm;
  speciality?: string;
  specialization_name?: string;
  faculty?: string;
  graduation_year: number;
  gpa?: string;
}

export interface DiplomaUpdateRequest {
  student_full_name?: string;
  student_full_name_en?: string;
  speciality?: string;
  specialization_name?: string;
  faculty?: string;
  gpa?: string;
}

export interface DiplomaVersion {
  id: string;
  version_number: number;
  data_snapshot: string | null;
  change_reason: string | null;
  changed_by_id: string | null;
  created_at: string | null;
}

// === University Requests ===
export interface UniversityCreateRequest {
  name: string;
  code: string;
  address?: string;
  phone?: string;
  email?: string;
  website?: string;
}

export interface UniversityUpdateRequest {
  name?: string;
  address?: string;
  phone?: string;
  email?: string;
  website?: string;
}

// === User Requests ===
export interface CreateUserRequest {
  email: string;
  password: string;
  full_name: string;
  role: UserRole;
  university_id?: string;
}

// === Audit ===
export interface AuditLogEntry {
  id: string;
  user_id: string | null;
  user_name: string | null;
  action: string;
  entity_type: string;
  entity_id: string | null;
  details: string | null;
  ip_address: string | null;
  created_at: string;
}

// === Admin Stats ===
export interface AdminStats {
  total_diplomas: number;
  total_universities: number;
  total_users: number;
  diplomas_by_status: {
    active: number;
    pending: number;
    revoked: number;
  };
  verifications: {
    total_checks: number;
    found_count: number;
    not_found_count: number;
    revoked_count: number;
  };
}

export interface UniversityStats {
  total_diplomas: number;
  diplomas_by_status: {
    active: number;
    pending: number;
    revoked: number;
  };
}

// === Batch Import ===
export interface BatchCreateResult {
  total: number;
  created: number;
  failed: number;
  errors: Array<{ index: number; diploma_number: string; error: string }>;
}

// === Password Change ===
export interface PasswordChangeRequest {
  current_password: string;
  new_password: string;
}
