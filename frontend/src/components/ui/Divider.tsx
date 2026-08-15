import { clsx } from "clsx";
import { twMerge } from "tailwind-merge";

interface DividerProps {
  className?: string;
}

export function Divider({ className }: DividerProps) {
  return <hr className={twMerge(clsx("my-6 border-gray-200"), className)} />;
}
