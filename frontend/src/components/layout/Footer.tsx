import { Link } from "react-router-dom";
import { Shield, Mail, Phone, MapPin } from "lucide-react";
import { useTranslation } from "../../i18n";

export function Footer() {
  const { t } = useTranslation();

  return (
    <footer className="bg-primary-800 text-white">
      <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
        <div className="grid gap-8 sm:grid-cols-2 lg:grid-cols-3">
          <div>
            <div className="flex items-center gap-2">
              <Shield className="h-6 w-6" />
              <span className="text-lg font-bold">BlockDiploma</span>
            </div>
            <p className="mt-3 text-sm text-primary-200">
              {t("footer.description")}
            </p>
          </div>

          <div>
            <h3 className="text-sm font-semibold uppercase tracking-wider text-primary-300">
              {t("footer.links")}
            </h3>
            <ul className="mt-3 space-y-2">
              <li>
                <Link to="/" className="text-sm text-primary-200 hover:text-white transition-colors">
                  {t("nav.home")}
                </Link>
              </li>
              <li>
                <Link to="/verify" className="text-sm text-primary-200 hover:text-white transition-colors">
                  {t("nav.verify")}
                </Link>
              </li>
              <li>
                <Link to="/login" className="text-sm text-primary-200 hover:text-white transition-colors">
                  {t("nav.login")}
                </Link>
              </li>
            </ul>
          </div>

          <div>
            <h3 className="text-sm font-semibold uppercase tracking-wider text-primary-300">
              {t("footer.contact")}
            </h3>
            <ul className="mt-3 space-y-2">
              <li className="flex items-center gap-2 text-sm text-primary-200">
                <Mail className="h-4 w-4" />
                info@blockdiploma.uz
              </li>
              <li className="flex items-center gap-2 text-sm text-primary-200">
                <Phone className="h-4 w-4" />
                +998 65 221 00 00
              </li>
              <li className="flex items-center gap-2 text-sm text-primary-200">
                <MapPin className="h-4 w-4" />
                Buxoro, O'zbekiston
              </li>
            </ul>
          </div>
        </div>

        <div className="mt-10 border-t border-primary-700 pt-6">
          <p className="text-center text-sm text-primary-300">
            {t("footer.copyright")}
          </p>
        </div>
      </div>
    </footer>
  );
}
