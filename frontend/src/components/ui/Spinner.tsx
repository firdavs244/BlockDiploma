import { clsx } from "clsx";
import { twMerge } from "tailwind-merge";

interface SpinnerProps {
  size?: "sm" | "md" | "lg";
  className?: string;
}

const sizeStyles = {
  sm: "h-4 w-4",
  md: "h-8 w-8",
  lg: "h-12 w-12",
} as const;

export function Spinner({ size = "md", className }: SpinnerProps) {
  return (
    <div
      className={twMerge(
        clsx(
          "animate-spin rounded-full border-2 border-gray-200 border-t-primary-700",
          sizeStyles[size],
          className,
        ),
      )}
      role="status"
      aria-label="Loading"
    >
      <span className="sr-only">Loading...</span>
    </div>
  );
}
