import { useState } from "react";
import { Download } from "lucide-react";
import { Button } from "../ui/Button";
import { exportDiplomasJSON } from "../../api/diplomas";

export function ExportButton() {
  const [isLoading, setIsLoading] = useState(false);

  const handleExport = async () => {
    setIsLoading(true);
    try {
      const data = await exportDiplomasJSON();
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "diplomas_export.json";
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      // silently fail — toast could be added later
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Button variant="outline" size="sm" onClick={handleExport} loading={isLoading}>
      <Download className="mr-1 h-4 w-4" />
      Eksport
    </Button>
  );
}
