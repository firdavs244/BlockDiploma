import type { ReactNode } from "react";
import { clsx } from "clsx";
import { twMerge } from "tailwind-merge";

const sizeStyles = {
  sm: "max-w-2xl",
  md: "max-w-4xl",
  lg: "max-w-6xl",
  xl: "max-w-7xl",
} as const;

interface ContainerProps {
  children: ReactNode;
  className?: string;
  size?: keyof typeof sizeStyles;
}

export function Container({ children, className, size = "lg" }: ContainerProps) {
  return (
    <div className={twMerge(clsx("mx-auto px-4 sm:px-6 lg:px-8", sizeStyles[size], className))}>
      {children}
    </div>
  );
}
