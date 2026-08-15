import type { LucideIcon } from "lucide-react";
import { TrendingUp, TrendingDown } from "lucide-react";

interface StatsCardProps {
  title: string;
  value: number | string;
  icon: LucideIcon;
  trend?: "up" | "down" | "neutral";
  trendValue?: string;
  color?: "blue" | "green" | "red" | "amber";
}

const colorClasses: Record<string, { bg: string; text: string }> = {
  blue: { bg: "bg-blue-50", text: "text-blue-600" },
  green: { bg: "bg-green-50", text: "text-green-600" },
  red: { bg: "bg-red-50", text: "text-red-600" },
  amber: { bg: "bg-amber-50", text: "text-amber-600" },
};

export function StatsCard({ title, value, icon: Icon, trend, trendValue, color = "blue" }: StatsCardProps) {
  const c = colorClasses[color];

  return (
    <div className="rounded-xl border border-gray-200 bg-white p-5">
      <div className="flex items-center justify-between">
        <div className={`rounded-lg p-2.5 ${c.bg}`}>
          <Icon className={`h-5 w-5 ${c.text}`} />
        </div>
        <span className="text-sm text-gray-500">{title}</span>
      </div>
      <p className="mt-3 text-3xl font-bold text-gray-900">{value}</p>
      {trend && trendValue && (
        <div className="mt-2 flex items-center gap-1">
          {trend === "up" && <TrendingUp className="h-4 w-4 text-green-500" />}
          {trend === "down" && <TrendingDown className="h-4 w-4 text-red-500" />}
          <span
            className={`text-sm font-medium ${
              trend === "up" ? "text-green-600" : trend === "down" ? "text-red-600" : "text-gray-500"
            }`}
          >
            {trendValue}
          </span>
        </div>
      )}
    </div>
  );
}
