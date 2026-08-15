import { type ReactNode } from "react";
import { clsx } from "clsx";
import { twMerge } from "tailwind-merge";

interface CardProps {
  className?: string;
  children: ReactNode;
}

interface CardSectionProps {
  className?: string;
  children: ReactNode;
}

export function Card({ className, children }: CardProps) {
  return (
    <div
      className={twMerge(
        clsx("rounded-xl border border-gray-200 bg-white shadow-sm", className),
      )}
    >
      {children}
    </div>
  );
}

export function CardHeader({ className, children }: CardSectionProps) {
  return (
    <div className={twMerge(clsx("border-b border-gray-200 px-6 py-4", className))}>
      {children}
    </div>
  );
}

export function CardBody({ className, children }: CardSectionProps) {
  return <div className={twMerge(clsx("px-6 py-4", className))}>{children}</div>;
}

export function CardFooter({ className, children }: CardSectionProps) {
  return (
    <div className={twMerge(clsx("border-t border-gray-200 px-6 py-4", className))}>
      {children}
    </div>
  );
}
