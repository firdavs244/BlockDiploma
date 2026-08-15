import { useEffect, useState, useRef } from "react";
import { FileCheck, Building2, Search } from "lucide-react";
import { Container } from "../ui/Container";
import { Skeleton } from "../ui/Skeleton";
import { formatNumber } from "../../utils/format";
import { getPublicStats } from "../../api/stats";
import { useTranslation } from "../../i18n";
import type { PublicStats } from "../../types";

function useAnimatedCounter(target: number, duration: number = 1500): number {
  const [value, setValue] = useState(0);
  const startTime = useRef<number | null>(null);

  useEffect(() => {
    if (target === 0) return;
    startTime.current = null;

    const step = (timestamp: number) => {
      if (!startTime.current) startTime.current = timestamp;
      const elapsed = timestamp - startTime.current;
      const progress = Math.min(elapsed / duration, 1);
      setValue(Math.floor(progress * target));
      if (progress < 1) {
        requestAnimationFrame(step);
      }
    };

    requestAnimationFrame(step);
  }, [target, duration]);

  return value;
}

interface StatCardProps {
  icon: typeof FileCheck;
  value: number;
  label: string;
  loading: boolean;
}

function StatCard({ icon: Icon, value, label, loading }: StatCardProps) {
  const animated = useAnimatedCounter(value);

  if (loading) {
    return (
      <div className="text-center">
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-xl bg-primary-50">
          <Icon className="h-6 w-6 text-primary-700" />
        </div>
        <Skeleton width="120px" height="40px" className="mx-auto mt-3" />
        <Skeleton width="160px" height="16px" className="mx-auto mt-2" />
      </div>
    );
  }

  return (
    <div className="text-center">
      <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-xl bg-primary-50">
        <Icon className="h-6 w-6 text-primary-700" />
      </div>
      <div className="mt-3 text-3xl font-extrabold text-primary-700 sm:text-4xl">
        {formatNumber(animated)}
      </div>
      <div className="mt-1 text-sm font-medium text-gray-600">{label}</div>
    </div>
  );
}

export function StatsSection() {
  const { t } = useTranslation();
  const [stats, setStats] = useState<PublicStats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    getPublicStats()
      .then((data) => {
        if (!cancelled) setStats(data);
      })
      .catch(() => {
        if (!cancelled) setStats({ total_diplomas: 0, total_universities: 0, total_verifications_today: 0 });
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => { cancelled = true; };
  }, []);

  return (
    <section className="py-16 md:py-24">
      <Container>
        <h2 className="text-center text-3xl font-bold text-gray-900">{t("stats.title")}</h2>
        <div className="mt-12 grid gap-8 sm:grid-cols-3">
          <StatCard
            icon={FileCheck}
            value={stats?.total_diplomas ?? 0}
            label={t("stats.diplomas")}
            loading={loading}
          />
          <StatCard
            icon={Building2}
            value={stats?.total_universities ?? 0}
            label={t("stats.universities")}
            loading={loading}
          />
          <StatCard
            icon={Search}
            value={stats?.total_verifications_today ?? 0}
            label={t("stats.verifications")}
            loading={loading}
          />
        </div>
        <p className="mt-8 text-center text-sm text-gray-500">
          {t("stats.realtime")}
        </p>
      </Container>
    </section>
  );
}
