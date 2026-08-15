import type { ReactNode } from "react";
import { clsx } from "clsx";
import { twMerge } from "tailwind-merge";
import { Info, CheckCircle2, AlertTriangle, XCircle, X } from "lucide-react";

const variants = {
  info: { bg: "bg-blue-50", text: "text-blue-800", border: "border-blue-200", Icon: Info },
  success: { bg: "bg-green-50", text: "text-green-800", border: "border-green-200", Icon: CheckCircle2 },
  warning: { bg: "bg-amber-50", text: "text-amber-800", border: "border-amber-200", Icon: AlertTriangle },
  error: { bg: "bg-red-50", text: "text-red-800", border: "border-red-200", Icon: XCircle },
} as const;

interface AlertProps {
  variant: keyof typeof variants;
  title?: string;
  children: ReactNode;
  onClose?: () => void;
  className?: string;
}

export function Alert({ variant, title, children, onClose, className }: AlertProps) {
  const { bg, text, border, Icon } = variants[variant];

  return (
    <div
      className={twMerge(
        clsx("flex gap-3 rounded-lg border p-4", bg, text, border, className),
      )}
      role="alert"
    >
      <Icon className="mt-0.5 h-5 w-5 flex-shrink-0" />
      <div className="flex-1">
        {title && <p className="font-semibold">{title}</p>}
        <div className={clsx(title && "mt-1", "text-sm")}>{children}</div>
      </div>
      {onClose && (
        <button onClick={onClose} className="flex-shrink-0 rounded p-1 hover:opacity-70">
          <X className="h-4 w-4" />
        </button>
      )}
    </div>
  );
}
