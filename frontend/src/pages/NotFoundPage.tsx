import { Link } from "react-router-dom";
import { Home, FileQuestion } from "lucide-react";
import { Button } from "../components/ui/Button";
import { useDocumentTitle } from "../hooks/useDocumentTitle";

export default function NotFoundPage() {
  useDocumentTitle("404 — BlockDiploma");

  return (
    <div className="flex min-h-[60vh] flex-col items-center justify-center px-4 py-16">
      <FileQuestion className="h-20 w-20 text-gray-300" />
      <h1 className="mt-6 text-8xl font-extrabold text-primary-700">404</h1>
      <h2 className="mt-4 text-2xl font-bold text-gray-900">Sahifa topilmadi</h2>
      <p className="mt-2 text-gray-600">Siz qidirayotgan sahifa mavjud emas yoki ko'chirilgan.</p>
      <div className="mt-8">
        <Link to="/">
          <Button variant="primary" size="md">
            <Home className="mr-2 h-4 w-4" />
            Bosh sahifaga qaytish
          </Button>
        </Link>
      </div>
    </div>
  );
}
