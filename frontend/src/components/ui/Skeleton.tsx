import { clsx } from "clsx";
import { twMerge } from "tailwind-merge";

interface SkeletonProps {
  width?: string;
  height?: string;
  rounded?: boolean;
  className?: string;
}

export function Skeleton({ width = "100%", height = "20px", rounded = false, className }: SkeletonProps) {
  return (
    <div
      className={twMerge(
        clsx("animate-pulse bg-gray-200", rounded ? "rounded-full" : "rounded", className),
      )}
      style={{ width, height }}
    />
  );
}
