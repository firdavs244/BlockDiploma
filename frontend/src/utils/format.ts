import type { Degree, DiplomaStatus, EducationForm, UserRole } from "../types";

const UZ_MONTHS = [
  "Yanvar", "Fevral", "Mart", "Aprel", "May", "Iyun",
  "Iyul", "Avgust", "Sentyabr", "Oktyabr", "Noyabr", "Dekabr",
];

export function formatDate(isoString: string): string {
  const d = new Date(isoString);
  if (isNaN(d.getTime())) return isoString;
  return `${d.getDate()} ${UZ_MONTHS[d.getMonth()]} ${d.getFullYear()}`;
}

export function formatDateTime(isoString: string): string {
  const d = new Date(isoString);
  if (isNaN(d.getTime())) return isoString;
  const hours = String(d.getHours()).padStart(2, "0");
  const minutes = String(d.getMinutes()).padStart(2, "0");
  return `${d.getDate()} ${UZ_MONTHS[d.getMonth()]} ${d.getFullYear()}, ${hours}:${minutes}`;
}

export function formatNumber(num: number): string {
  return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, " ");
}

export function truncateHash(hash: string | null, chars: number = 8): string {
  if (!hash) return "—";
  if (hash.length <= chars * 2 + 2) return hash;
  return `${hash.slice(0, chars + 2)}...${hash.slice(-chars)}`;
}

export function degreeLabel(degree: Degree): string {
  const map: Record<Degree, string> = {
    BACHELOR: "Bakalavr",
    MASTER: "Magistr",
    PHD: "PhD",
    DSC: "Fan doktori",
  };
  return map[degree] ?? degree;
}

export function educationFormLabel(form: EducationForm): string {
  const map: Record<EducationForm, string> = {
    KUNDUZGI: "Kunduzgi",
    SIRTQI: "Sirtqi",
    KECHKI: "Kechki",
  };
  return map[form] ?? form;
}

export function statusLabel(status: DiplomaStatus): string {
  const map: Record<DiplomaStatus, string> = {
    ACTIVE: "Faol",
    PENDING: "Kutilmoqda",
    REVOKED: "Bekor qilingan",
    ARCHIVED: "Arxivlangan",
  };
  return map[status] ?? status;
}

export function roleLabel(role: UserRole): string {
  const map: Record<UserRole, string> = {
    SUPER_ADMIN: "Bosh administrator",
    MINISTRY: "Vazirlik",
    UNIVERSITY_ADMIN: "Universitet admini",
    UNIVERSITY_OPERATOR: "Universitet operatori",
  };
  return map[role] ?? role;
}
