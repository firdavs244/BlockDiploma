import React from "react";
import { Spinner } from "./Spinner";

interface Column<T> {
  key: string;
  header: string;
  render?: (item: T) => React.ReactNode;
  width?: string;
}

interface TableProps<T> {
  columns: Column<T>[];
  data: T[];
  isLoading?: boolean;
  emptyMessage?: string;
  onRowClick?: (item: T) => void;
  rowKey: keyof T | ((item: T) => string);
}

function getKey<T>(item: T, rowKey: keyof T | ((item: T) => string)): string {
  if (typeof rowKey === "function") return rowKey(item);
  return String(item[rowKey]);
}

function getValue<T>(item: T, key: string): unknown {
  return (item as Record<string, unknown>)[key];
}

export function Table<T>({
  columns,
  data,
  isLoading,
  emptyMessage = "Ma'lumotlar topilmadi",
  onRowClick,
  rowKey,
}: TableProps<T>) {
  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-12">
        <Spinner size="lg" />
      </div>
    );
  }

  if (data.length === 0) {
    return (
      <div className="py-12 text-center text-gray-500">{emptyMessage}</div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-[640px]">
        <thead>
          <tr className="border-b border-gray-200 bg-gray-50">
            {columns.map((col) => (
              <th
                key={col.key}
                className="px-4 py-3 text-left text-xs font-semibold uppercase tracking-wider text-gray-500"
                style={col.width ? { width: col.width } : undefined}
              >
                {col.header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-100">
          {data.map((item) => (
            <tr
              key={getKey(item, rowKey)}
              onClick={onRowClick ? () => onRowClick(item) : undefined}
              className={`transition-colors hover:bg-gray-50 ${onRowClick ? "cursor-pointer" : ""}`}
            >
              {columns.map((col) => (
                <td key={col.key} className="px-4 py-3 text-sm text-gray-700">
                  {col.render ? col.render(item) : String(getValue(item, col.key) ?? "—")}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export type { Column, TableProps };
