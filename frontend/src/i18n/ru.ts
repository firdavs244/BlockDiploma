export const ru: Record<string, string> = {
  // Header
  "nav.verify": "Проверка",
  "nav.login": "Вход",
  "nav.dashboard": "Панель",
  "nav.logout": "Выход",
  "nav.home": "Главная",

  // Hero
  "hero.badge": "На основе технологии блокчейн",
  "hero.title": "Проверьте диплом за одну секунду",
  "hero.subtitle":
    "Надежная, быстрая и бесплатная проверка дипломов университетов Узбекистана через блокчейн",
  "hero.search_placeholder": "Введите номер диплома, например: AA 0012345",
  "hero.university_placeholder": "Код университета, например: BUXDU",
  "hero.search_button": "Проверить",
  "hero.free_note":
    "Проверка полностью бесплатна и не требует регистрации",

  // Features
  "features.title": "Почему BlockDiploma?",
  "features.security.title": "Подделка невозможна",
  "features.security.text":
    "Благодаря технологии блокчейн данные дипломов хранятся неизменяемым образом. Никто — даже создатели системы — не может изменить данные.",
  "features.speed.title": "Результат за 2 секунды",
  "features.speed.text":
    "Не нужно обращаться в университет или ждать днями. Отсканируйте QR-код или введите номер диплома — результат мгновенно.",
  "features.free.title": "Полностью бесплатно",
  "features.free.text":
    "Услуга проверки дипломов бесплатна для всех. Регистрация не требуется. Неограниченное количество проверок.",

  // How it works
  "how.title": "Как это работает?",
  "how.step1.title": "Университет выдает диплом",
  "how.step1.text":
    "Университет вносит данные диплома выпускника в систему. Данные записываются в блокчейн и IPFS.",
  "how.step2.title": "Создается QR-код",
  "how.step2.text":
    "Для каждого диплома создается уникальный QR-код и хеш блокчейна. Выпускник получает QR-код.",
  "how.step3.title": "Любой может проверить",
  "how.step3.text":
    "Работодатель или другая организация сканирует QR-код или вводит номер диплома. Результат за 2 секунды.",

  // Stats
  "stats.title": "В цифрах",
  "stats.diplomas": "Подтвержденные дипломы",
  "stats.universities": "Университеты",
  "stats.verifications": "Проверки сегодня",
  "stats.realtime": "Статистика обновляется в реальном времени",

  // CTA
  "cta.title": "Проверьте свой диплом сейчас",
  "cta.text":
    "Бесплатно, быстро и надежно. Определите подлинность вашего диплома с помощью блокчейн-технологии.",
  "cta.button": "Начать проверку",

  // Verify page
  "verify.title": "Проверка диплома",
  "verify.subtitle":
    "Проверьте подлинность по номеру диплома или хешу блокчейна",
  "verify.tab.number": "Номер диплома",
  "verify.tab.hash": "Хеш блокчейна",
  "verify.diploma_number": "Номер диплома",
  "verify.university_code": "Код университета",
  "verify.button": "Проверить",
  "verify.loading": "Проверка через блокчейн...",
  "verify.hash_label": "Хеш блокчейна",
  "verify.hash_placeholder": "0x...",
  "verify.err.number_required": "Введите номер диплома",
  "verify.err.number_format": "Формат: AA 0012345 (2 буквы, пробел, 7 цифр)",
  "verify.err.code_required": "Введите код университета",
  "verify.err.hash_required": "Введите хеш блокчейна",
  "verify.err.hash_format": "Формат: 0x... (66 символов)",

  // Verification results
  "result.verified": "Диплом подтвержден",
  "result.verified_at": "Проверено",
  "result.active": "АКТИВЕН",
  "result.diploma_info": "Данные диплома",
  "result.education_info": "Данные об образовании",
  "result.diploma_number": "Номер диплома",
  "result.student": "Студент",
  "result.faculty": "Факультет",
  "result.speciality": "Специальность",
  "result.degree": "Степень",
  "result.education_form": "Форма обучения",
  "result.graduation_year": "Год окончания",
  "result.gpa": "GPA",
  "result.revoked": "Диплом отозван",
  "result.revoked_badge": "ОТОЗВАН",
  "result.revoked_warning":
    "Этот диплом был отозван. Для получения дополнительной информации обратитесь в соответствующий университет.",
  "result.revoked_note": "Этот диплом недействителен или отозван",
  "result.not_found": "Диплом не найден",
  "result.not_found_text":
    "Диплом, соответствующий введенным данным, не найден в системе",
  "result.what_to_do": "Что делать?",
  "result.tip1": "Проверьте номер диплома и код университета",
  "result.tip2": "Обратите внимание на регистр букв",
  "result.tip3":
    "Если диплом выдан недавно, его внесение в систему может занять некоторое время",
  "result.tip4": "Если проблема сохраняется, обратитесь в университет",

  // Login page
  "login.title": "Вход в систему",
  "login.subtitle": "Продолжите как сотрудник университета",
  "login.email": "Email",
  "login.email_placeholder": "ваш@email.uz",
  "login.password": "Пароль",
  "login.password_placeholder": "Введите пароль",
  "login.button": "Войти",
  "login.footer": "Только для зарегистрированных сотрудников университетов",
  "login.err.email_required": "Введите email",
  "login.err.email_format": "Неправильный формат email",
  "login.err.password_required": "Введите пароль",
  "login.err.password_min": "Пароль должен содержать минимум 6 символов",

  // Footer
  "footer.description":
    "Система верификации дипломов на основе технологии блокчейн",
  "footer.links": "Ссылки",
  "footer.contact": "Контакты",
  "footer.copyright": "2025 BlockDiploma. Все права защищены.",

  // Common
  "common.document_title": "BlockDiploma — Система верификации дипломов",
};
