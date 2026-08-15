import { Table, type Column } from "../ui/Table";
import { Badge } from "../ui/Badge";
import { roleLabel } from "../../utils/format";
import type { UserProfile } from "../../types";

interface UserTableProps {
  users: UserProfile[];
  isLoading: boolean;
}

export function UserTable({ users, isLoading }: UserTableProps) {
  const columns: Column<UserProfile>[] = [
    {
      key: "full_name",
      header: "Ism",
      render: (u) => <span className="font-medium">{u.full_name}</span>,
    },
    { key: "email", header: "Email" },
    {
      key: "role",
      header: "Rol",
      render: (u) => <Badge variant="info">{roleLabel(u.role)}</Badge>,
    },
    {
      key: "university_name",
      header: "Universitet",
      render: (u) => <span>{u.university_name ?? "—"}</span>,
    },
    {
      key: "is_active",
      header: "Holat",
      render: (u) => (
        <Badge variant={u.is_active ? "success" : "error"}>
          {u.is_active ? "Faol" : "Nofaol"}
        </Badge>
      ),
      width: "100px",
    },
  ];

  return (
    <Table<UserProfile>
      columns={columns}
      data={users}
      isLoading={isLoading}
      emptyMessage="Foydalanuvchilar topilmadi"
      rowKey="id"
    />
  );
}
