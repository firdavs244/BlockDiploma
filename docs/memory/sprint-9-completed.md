# Sprint 9 (FINAL) — Differentiating Features

**Status:** COMPLETED
**Date:** 2026-03-21

---

## Test Results

| Suite              | Result           |
|--------------------|------------------|
| verify.sh          | 28/28 PASSED     |
| Integration tests  | 72/72 PASSED     |
| Unit tests         | 197/198 PASSED*  |
| PDF Certificate    | Manually verified (8666 bytes, valid %PDF) |

\* 1 pre-existing failure (`test_initialize_missing_file_raises`) unrelated to Sprint 9.

---

## Feature 1: Multi-language Support (uz / ru / en)

### Overview
Full i18n system with Uzbek Latin (default), Russian, and English. Language preference persisted to localStorage.

### Files Created
- `frontend/src/i18n/uz.ts` — Uzbek translations (~120 keys)
- `frontend/src/i18n/ru.ts` — Russian translations (~120 keys)
- `frontend/src/i18n/en.ts` — English translations (~120 keys)
- `frontend/src/i18n/index.ts` — Zustand store (`useI18nStore`), `useTranslation()` hook, `localeLabels`, localStorage persistence

### Files Modified (16 components)
- `Header.tsx` — Globe icon language switcher dropdown (O'zbek / Russkiy / English), outside-click close, all strings translated
- `Footer.tsx` — description, links header, contact header, nav links, copyright
- `HomePage.tsx` — document title
- `HeroSection.tsx` — badge, title, subtitle, placeholders, button, note
- `FeaturesSection.tsx` — features array moved inside component, all translated
- `HowItWorksSection.tsx` — steps array moved inside component, all translated
- `StatsSection.tsx` — title, stat labels, realtime note
- `CTASection.tsx` — title, text, button
- `VerifyPage.tsx` — title, subtitle, document title
- `SearchForm.tsx` — tab labels, input labels, validation, button
- `VerificationResult.tsx` — loading text
- `ResultSuccess.tsx` — all field labels, headers, badges
- `ResultRevoked.tsx` — all field labels, revoked warnings
- `ResultNotFound.tsx` — heading, text, tips
- `LoginPage.tsx` — title, subtitle, footer, document title
- `LoginForm.tsx` — validation messages, labels, placeholders, button

### Architecture
```
useTranslation() -> { t, locale, setLocale }
t("nav.home") -> translations[locale]["nav"]["home"] || translations["uz"]["nav"]["home"] || "nav.home"
```

---

## Feature 2: Cyrillic-Latin Transliteration

### Overview
Automatic transliteration for Uzbek Cyrillic <-> Latin in diploma search. Both backend (Python) and frontend (TypeScript) implementations.

### Files Created
- `backend/app/utils/__init__.py`
- `backend/app/utils/transliterate.py` — `cyrillic_to_latin()`, `latin_to_cyrillic()`, `get_transliterated_variants()`
- `frontend/src/utils/transliterate.ts` — TypeScript mirror with same mappings

### Files Modified
- `backend/app/repositories/diploma_repo.py`:
  - `search_by_student_name()` — uses transliterated variants with `or_(*conditions)`
  - `search()` — generates transliterated variants for both name and number conditions

### Mapping
Complete Uzbek alphabet mapping including digraphs (Sh, Ch, O', G', etc.) with proper case handling.

---

## Feature 3: PDF Certificate with QR Code

### Overview
Generates downloadable PDF certificates with diploma information, blockchain hashes, and a QR code linking to the public verification page.

### Dependencies Added
- `reportlab>=4.0` — PDF generation
- `qrcode>=7.0` — QR code generation
- `Pillow>=10.0` — Image processing

### Files Created
- `backend/app/services/certificate_service.py` — `generate_certificate_pdf(diploma, verify_base_url)` returns bytes
  - Double border design
  - University name header
  - Student name, diploma info table (number, degree, form, year, faculty, specialization, GPA)
  - Blockchain hash and TX hash display
  - QR code pointing to verify URL
  - Footer with generation date and status

### Files Modified
- `backend/app/api/v1/routes/diplomas.py` — Added `GET /{diploma_id}/certificate` endpoint returning `application/pdf`
- `frontend/src/components/diplomas/DiplomaDetail.tsx` — Added "Sertifikat" download button
- `frontend/src/api/diplomas.ts` — Added `downloadCertificate()` function (blob download)

---

## Feature 4: Telegram Notification Bot

### Overview
Optional Telegram Bot API integration for real-time notifications on diploma issuance, revocation, and university registration.

### Configuration
- `TELEGRAM_BOT_TOKEN` — Bot API token (empty = disabled)
- `TELEGRAM_CHAT_ID` — Target chat/group ID (empty = disabled)

### Files Created
- `backend/app/services/telegram_service.py` — `TelegramService` class
  - `enabled` property (both token and chat_id must be set)
  - `send_message()` — POST to Telegram Bot API with HTML parse_mode
  - `notify_diploma_issued()` — diploma details notification
  - `notify_diploma_revoked()` — revocation notification with reason
  - `notify_university_registered()` — new university notification

### Files Modified
- `backend/app/config.py` — Added `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`
- `backend/app/services/diploma_service.py` — Telegram notification after issue/revoke
- `backend/app/services/university_service.py` — Telegram notification after registration
- `backend/app/api/v1/dependencies.py` — Singleton `TelegramService`, injected into diploma/university services

### Error Handling
All telegram calls wrapped in try/except — failures are logged but never block the main operation.

---

## Feature Comparison Matrix

| Feature                        | BlockDiploma | MIT Blockcerts | Hemis   |
|-------------------------------|:------------:|:--------------:|:-------:|
| Blockchain verification       | +            | +              | -       |
| QR code verification          | +            | +              | -       |
| PDF certificate generation    | +            | -              | +       |
| Multi-language (uz/ru/en)     | +            | -              | +/-     |
| Cyrillic-Latin transliteration| +            | -              | -       |
| Telegram notifications        | +            | -              | -       |
| Batch import                  | +            | +              | +       |
| Diploma versioning/history    | +            | -              | -       |
| Public verification portal    | +            | +              | -       |
| University-scoped RBAC        | +            | -              | +       |
| Rate limiting                 | +            | -              | +/-     |
| Audit logging                 | +            | -              | +       |
| Smart contract upgradability  | +            | -              | N/A     |
| REST API                      | +            | +              | +       |
| Real-time statistics          | +            | -              | +/-     |

### Differentiating Advantages
1. **Transliteration** — Unique to BlockDiploma; searches work across Cyrillic/Latin seamlessly
2. **Telegram integration** — Real-time notifications for administrators, no equivalent in competitors
3. **PDF + QR combo** — Certificate with embedded QR linking directly to blockchain verification
4. **Multi-language with Uzbek** — Native O'zbek Latin support with full Russian and English

---

## Docker Services (7 containers)

| Service    | Image                     | Status  |
|------------|---------------------------|---------|
| postgres   | postgres:16-alpine        | Healthy |
| redis      | redis:7-alpine            | Healthy |
| blockchain | blockdiploma-blockchain   | Healthy |
| deployer   | blockdiploma-deployer     | Exited (OK) |
| backend    | blockdiploma-backend      | Healthy |
| frontend   | blockdiploma-frontend     | Running |
| nginx      | nginx:alpine              | Running |

---

## Cumulative Sprint Summary (All Sprints)

| Sprint | Focus                        | Status    |
|--------|------------------------------|-----------|
| 1      | Project setup, Docker, DB    | Completed |
| 2      | Auth, RBAC, JWT              | Completed |
| 3      | Smart contracts, blockchain  | Completed |
| 4      | Diploma CRUD, versioning     | Completed |
| 5      | Verification portal          | Completed |
| 6      | Statistics, audit, export    | Completed |
| 7      | Frontend (React + Tailwind)  | Completed |
| 8      | Batch import, rate limiting  | Completed |
| 9      | Differentiating features     | Completed |
