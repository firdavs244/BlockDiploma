import { useNavigate } from "react-router-dom";
import { Table, type Column } from "../ui/Table";
import { StatusBadge } from "../ui/StatusBadge";
import { Badge } from "../ui/Badge";
import { formatDate, degreeLabel } from "../../utils/format";
import type { Diploma } from "../../types";

interface DiplomaTableProps {
  diplomas: Diploma[];
  isLoading: boolean;
  onRowClick?: (diploma: Diploma) => void;
}

export function DiplomaTable({ diplomas, isLoading, onRowClick }: DiplomaTableProps) {
  const navigate = useNavigate();

  const handleClick = (diploma: Diploma) => {
    if (onRowClick) {
      onRowClick(diploma);
    } else {
      navigate(`/dashboard/diplomas/${diploma.id}`);
    }
  };

  const columns: Column<Diploma>[] = [
    {
      key: "diploma_number",
      header: "Diplom raqami",
      render: (d) => <span className="font-mono text-sm">{d.diploma_number}</span>,
      width: "140px",
    },
    {
      key: "student_full_name",
      header: "Talaba",
      render: (d) => <span className="font-medium">{d.student_full_name}</span>,
    },
    {
      key: "specialization_name",
      header: "Yo'nalish",
      render: (d) => (
        <span className="max-w-[180px] truncate inline-block" title={d.specialization_name ?? ""}>
          {d.specialization_name ?? "—"}
        </span>
      ),
    },
    {
      key: "degree",
      header: "Daraja",
      render: (d) => <Badge variant="info">{degreeLabel(d.degree)}</Badge>,
      width: "120px",
    },
    {
      key: "status",
      header: "Holat",
      render: (d) => <StatusBadge status={d.status} />,
      width: "120px",
    },
    {
      key: "created_at",
      header: "Sana",
      render: (d) => <span className="text-gray-500">{formatDate(d.created_at)}</span>,
      width: "140px",
    },
  ];

  return (
    <Table<Diploma>
      columns={columns}
      data={diplomas}
      isLoading={isLoading}
      emptyMessage="Diplomlar topilmadi"
      onRowClick={handleClick}
      rowKey="id"
    />
  );
}
