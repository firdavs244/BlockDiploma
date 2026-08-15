import { useEffect, useCallback } from "react";
import { DiplomaTable } from "../../components/diplomas/DiplomaTable";
import { DiplomaFilters } from "../../components/diplomas/DiplomaFilters";
import { Pagination } from "../../components/ui/Pagination";
import { useDocumentTitle } from "../../hooks/useDocumentTitle";
import { useDiplomaStore } from "../../store/diploma";

export default function DiplomasPage() {
  useDocumentTitle("Diplomlar — BlockDiploma");
  const { diplomas, pagination, isLoading, filters, fetchDiplomas, setFilter } = useDiplomaStore();

  useEffect(() => {
    fetchDiplomas(1);
  }, [fetchDiplomas, filters.search, filters.status, filters.degree, filters.year]);

  const handlePageChange = useCallback(
    (page: number) => {
      fetchDiplomas(page);
    },
    [fetchDiplomas]
  );

  const handleFilterChange = useCallback(
    (key: "status" | "search" | "degree" | "year", value: string) => {
      setFilter(key, value);
    },
    [setFilter]
  );

  return (
    <div className="space-y-4">
      <DiplomaFilters filters={filters} onFilterChange={handleFilterChange} onRefresh={() => fetchDiplomas(1)} />
      <div className="rounded-xl border border-gray-200 bg-white">
        <DiplomaTable diplomas={diplomas} isLoading={isLoading} />
        {pagination && pagination.pages > 1 && (
          <div className="border-t border-gray-100 px-4">
            <Pagination
              currentPage={pagination.page}
              totalPages={pagination.pages}
              onPageChange={handlePageChange}
            />
          </div>
        )}
      </div>
    </div>
  );
}
