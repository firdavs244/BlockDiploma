import { useEffect, useState } from "react";
import { UserPlus } from "lucide-react";
import { UserTable } from "../../components/users/UserTable";
import { UserForm } from "../../components/users/UserForm";
import { Modal } from "../../components/ui/Modal";
import { Button } from "../../components/ui/Button";
import { useDocumentTitle } from "../../hooks/useDocumentTitle";
import { useAuthStore } from "../../store/auth";
import { useNotificationStore } from "../../store/notification";
import * as usersApi from "../../api/users";
import type { UserProfile, UserRole, CreateUserRequest } from "../../types";

export default function UsersPage() {
  useDocumentTitle("Foydalanuvchilar — BlockDiploma");
  const user = useAuthStore((s) => s.user);
  const addNotification = useNotificationStore((s) => s.addNotification);

  const [users, setUsers] = useState<UserProfile[]>([]);
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);
  const [creating, setCreating] = useState(false);

  useEffect(() => {
    usersApi
      .listUsers()
      .then(setUsers)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const getAllowedRoles = (): UserRole[] => {
    switch (user?.role) {
      case "SUPER_ADMIN":
        return ["SUPER_ADMIN", "MINISTRY", "UNIVERSITY_ADMIN", "UNIVERSITY_OPERATOR"];
      case "MINISTRY":
        return ["UNIVERSITY_ADMIN"];
      case "UNIVERSITY_ADMIN":
        return ["UNIVERSITY_OPERATOR"];
      default:
        return [];
    }
  };

  const canCreate = getAllowedRoles().length > 0;

  const handleCreate = async (data: CreateUserRequest) => {
    setCreating(true);
    try {
      const newUser = await usersApi.createUser(data);
      setUsers((prev) => [newUser, ...prev]);
      setShowCreate(false);
      addNotification({ type: "success", title: "Foydalanuvchi yaratildi" });
    } catch {
      addNotification({ type: "error", title: "Yaratishda xatolik" });
    } finally {
      setCreating(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex justify-end">
        {canCreate && (
          <Button variant="primary" size="sm" onClick={() => setShowCreate(true)}>
            <UserPlus className="mr-1 h-4 w-4" />
            Foydalanuvchi qo'shish
          </Button>
        )}
      </div>

      <div className="rounded-xl border border-gray-200 bg-white">
        <UserTable users={users} isLoading={loading} />
      </div>

      <Modal isOpen={showCreate} onClose={() => setShowCreate(false)} title="Yangi foydalanuvchi">
        <UserForm
          onSubmit={handleCreate}
          isLoading={creating}
          allowedRoles={getAllowedRoles()}
          onCancel={() => setShowCreate(false)}
        />
      </Modal>
    </div>
  );
}
