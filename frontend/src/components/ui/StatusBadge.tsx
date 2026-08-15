import { Badge } from "./Badge";
import type { DiplomaStatus } from "../../types";

interface StatusBadgeProps {
  status: DiplomaStatus;
}

const statusConfig: Record<DiplomaStatus, { variant: "success" | "info" | "error" | "neutral"; label: string }> = {
  ACTIVE: { variant: "success", label: "Faol" },
  PENDING: { variant: "info", label: "Kutilmoqda" },
  REVOKED: { variant: "error", label: "Bekor qilingan" },
  ARCHIVED: { variant: "neutral", label: "Arxivlangan" },
};

export function StatusBadge({ status }: StatusBadgeProps) {
  const config = statusConfig[status] ?? { variant: "neutral" as const, label: status };
  return <Badge variant={config.variant}>{config.label}</Badge>;
}
