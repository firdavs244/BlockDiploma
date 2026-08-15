# BlockDiploma — Foydalanish bo'yicha to'liq qo'llanma

Bu qo'llanma loyihani ishga tushirish, har bir foydalanuvchi roli bo'yicha tizimdan foydalanish va barcha funksiyalarni batafsil tushuntiradi.

---

## Mundarija

1. [Loyihani ishga tushirish](#1-loyihani-ishga-tushirish)
2. [Tizim arxitekturasi](#2-tizim-arxitekturasi)
3. [Foydalanuvchi rollari](#3-foydalanuvchi-rollari)
4. [Umumiy sahifalar (Public)](#4-umumiy-sahifalar-public)
5. [SUPER_ADMIN — Tizim administratori](#5-super_admin--tizim-administratori)
6. [MINISTRY — Vazirlik xodimi](#6-ministry--vazirlik-xodimi)
7. [UNIVERSITY_ADMIN — Universitet administratori](#7-university_admin--universitet-administratori)
8. [UNIVERSITY_OPERATOR — Universitet registratori](#8-university_operator--universitet-registratori)
9. [API endpointlar ro'yxati](#9-api-endpointlar-royxati)
10. [Xatoliklarni bartaraf etish](#10-xatoliklarni-bartaraf-etish)

---

## 1. Loyihani ishga tushirish

### Talablar

- **Docker Desktop** o'rnatilgan bo'lishi kerak (Windows/macOS/Linux)
- **Make** buyruqlari uchun (ixtiyoriy — Docker Compose bevosita ishlatilishi mumkin)
- Kamida 4 GB bo'sh RAM

### Ishga tushirish

```bash
# 1. Loyihani klonlash
git clone <repository-url>
cd BlockDiploma

# 2. Barcha servislarni ishga tushirish (birinchi marta ~3–5 daqiqa)
docker compose up --build -d

# 3. Servislar holatini tekshirish
docker compose ps

# 4. Loglarni ko'rish
docker compose logs -f
```

Yoki Makefile orqali:

```bash
make up        # Ishga tushirish
make logs      # Loglarni ko'rish
make down      # To'xtatish
make clean     # To'xtatish + ma'lumotlarni o'chirish
make restart   # Qayta ishga tushirish
```

### Servislar

Barcha servislar tayyor bo'lgandan so'ng:

| Servis     | Manzil                | Tavsif                   |
| ---------- | --------------------- | ------------------------ |
| Frontend   | http://localhost      | Web-interfeys (React)    |
| Backend    | http://localhost:8000 | API server (FastAPI)     |
| API Docs   | http://localhost/docs | Swagger UI (interactive) |
| Blockchain | http://localhost:8545 | Hardhat local blockchain |
| PostgreSQL | localhost:5432        | Ma'lumotlar bazasi       |
| Redis      | localhost:6379        | Kesh va rate limiting    |

### Test foydalanuvchilar

Development muhitda quyidagi foydalanuvchilar avtomatik yaratiladi:

| Rol                  | Email                      | Parol            |
| -------------------- | -------------------------- | ---------------- |
| Tizim administratori | `admin@blockdiploma.uz`    | `Admin123!@#`    |
| Vazirlik xodimi      | `ministry@blockdiploma.uz` | `Ministry123!@#` |
| Universitet admini   | `admin@buxdu.uz`           | `BuxDU123!@#`    |
| Registrator          | `operator@buxdu.uz`        | `Operator123!@#` |

Test universitet: **Buxoro Davlat Universiteti (BUXDU)**

---

## 2. Tizim arxitekturasi

```
Foydalanuvchi
    |
    v
[ Nginx :80 ] ---- Reverse Proxy
    |         \
    v          v
[ React ]   [ FastAPI :8000 ]
  Frontend      |       |       \
                v       v        v
           [ PostgreSQL ] [ Redis ] [ Hardhat Blockchain ]
              :5432       :6379        :8545
```

**Ikki qavatli saqlash modeli:**

- **Blockchain (Hardhat/Polygon):** Faqat diplom xeshi va holati saqlanadi (o'zgarmas, ommaviy)
- **PostgreSQL:** Shaxsiy ma'lumotlar saqlanadi (o'zgaruvchan, maxfiy)
- **IPFS:** Diplom metadatasi shifrlangan holda zaxira sifatida saqlanadi

---

## 3. Foydalanuvchi rollari

Tizimda 4 ta rol mavjud. Har bir rolning imkoniyatlari quyidagicha:

| Imkoniyat                 | SUPER_ADMIN | MINISTRY | UNI_ADMIN | UNI_OPERATOR |
| ------------------------- | :---------: | :------: | :-------: | :----------: |
| Dashboard ko'rish         |      +      |    +     |     +     |      +       |
| Diplomlar ro'yxati        |  Barchasi   | Barchasi |  O'z uni  |   O'z uni    |
| Diplom chiqarish          |      +      |    —     |     +     |      +       |
| Diplom tahrirlash         |      +      |    —     |     +     |      +       |
| Diplom bekor qilish       |      +      |    +     |  O'z uni  |      —       |
| Ommaviy import (batch)    |      +      |    —     |     +     |      +       |
| Eksport (JSON)            |  Barchasi   | Barchasi |  O'z uni  |   O'z uni    |
| Foydalanuvchi yaratish    |      +      |    +     |  O'z uni  |      —       |
| Foydalanuvchilar ro'yxati |  Barchasi   | Barchasi |  O'z uni  |      —       |
| Universitetlar boshqarish |      +      |    +     |     —     |      —       |
| Audit log                 |      +      |    +     |     —     |      —       |
| Admin statistika          |      +      |    +     |     —     |      —       |
| Universitet statistikasi  |      +      |    +     |  O'z uni  |   O'z uni    |
| Parolni o'zgartirish      |      +      |    +     |     +     |      +       |

---

## 4. Umumiy sahifalar (Public)

Bu sahifalar tizimga kirmasdan ham foydalanish mumkin.

### 4.1 Bosh sahifa (`/`)

Loyiha haqida umumiy ma'lumot ko'rsatiladi: blockchain asosidagi diplom tekshirish tizimi ekanligi, platformadagi universitetlar va diplomlar soni.

### 4.2 Diplomni tekshirish (`/verify`)

**Har qanday shaxs** diplom haqiqiyligini tekshirishi mumkin:

1. http://localhost/verify sahifasiga o'ting
2. **Diplom raqami** va **Universitet kodi** kiriting
3. "Tekshirish" tugmasini bosing

**Natijalar:**

- **Tasdiqlangan (yashil):** Diplom haqiqiy — talaba ismi, mutaxassisligi, GPA ko'rsatiladi
- **Bekor qilingan (qizil):** Diplom bekor qilingan — sababi ko'rsatiladi
- **Topilmadi (sariq):** Bunday diplom tizimda mavjud emas

> Tekshirish tezligi cheklangan: 1 minutda 30 ta so'rovgacha (rate limit).

### 4.3 Kirish sahifasi (`/login`)

Email va parol bilan tizimga kirish. Muvaffaqiyatli kirgandan so'ng Dashboard sahifasiga yo'naltiriladi.

---

## 5. SUPER_ADMIN — Tizim administratori

**Login:** `admin@blockdiploma.uz` / `Admin123!@#`

Super admin butun tizimni boshqarishi mumkin. Kirganingizda chap menyu (sidebar) quyidagicha ko'rinadi:

```
Dashboard
Diplomlar
─────────────
Universitetlar
Foydalanuvchilar
Audit log
```

### 5.1 Dashboard (`/dashboard`)

4 ta statistik karta ko'rsatiladi:

- **Jami diplomlar** — tizimdagi barcha diplomlar soni
- **Faol diplomlar** — aktiv holatdagi diplomlar
- **Bekor qilinganlar** — bekor qilingan diplomlar soni
- **Bugungi tekshiruvlar** — bugun qilingan verifikatsiyalar

Pastda **so'nggi 5 ta diplom** jadval ko'rinishida.

### 5.2 Diplomlar (`/dashboard/diplomas`)

Barcha universitetlarning diplomlarini ko'rish va boshqarish:

- **Qidirish:** Ism yoki diplom raqami bo'yicha (debounce bilan)
- **Filtr:** Status bo'yicha — Barchasi / Faol / Kutilmoqda / Bekor qilingan
- **Diplom tafsilotlari:** Jadvaldan diplomga bosish orqali ko'rish
- **Bekor qilish:** Diplom tafsiloti sahifasida sabab ko'rsatib bekor qilish

### 5.3 Universitetlar (`/dashboard/universities`)

Barcha universitetlarni boshqarish:

- **Universitet qo'shish:** "Universitet qo'shish" tugmasi orqali forma to'ldirish:
  - Nomi (majburiy)
  - Kodi (majburiy, masalan: TATU, BUXDU)
  - Telefon, manzil, email, veb-sayt
- **Faollashtirish/To'xtatish:** Universitet kartasida toggle tugma
- **Qidirish:** Universitetlar orasida qidirish

### 5.4 Foydalanuvchilar (`/dashboard/users`)

Barcha foydalanuvchilarni boshqarish:

- Yangi foydalanuvchi yaratish (barcha rollar)
- Foydalanuvchilar ro'yxatini ko'rish

### 5.5 Audit log (`/dashboard/audit-log`)

Tizimdagi barcha harakatlar qayd etiladi:

- Kirish/Chiqish (`USER_LOGIN`, `USER_LOGOUT`)
- Diplom chiqarish/tahrirlash/bekor qilish (`DIPLOMA_ISSUED`, `DIPLOMA_UPDATED`, `DIPLOMA_REVOKED`)
- Diplom tekshirish (`DIPLOMA_VERIFIED`)
- Universitet qo'shish/o'chirish (`UNIVERSITY_REGISTERED`, `UNIVERSITY_DEACTIVATED`)
- Foydalanuvchi yaratish (`USER_CREATED`)

---

## 6. MINISTRY — Vazirlik xodimi

**Login:** `ministry@blockdiploma.uz` / `Ministry123!@#`

Vazirlik xodimi nazorat qilish uchun mo'ljallangan. Chap menyu:

```
Dashboard
Diplomlar
─────────────
Universitetlar
Foydalanuvchilar
Audit log
```

### Vazirllik xodimi imkoniyatlari

| Funksiya                  | Tafsilot                                              |
| ------------------------- | ----------------------------------------------------- |
| Dashboard                 | Admin statistika — barcha universitetlar bo'yicha     |
| Diplomlar ro'yxati        | Barcha universitetlar diplomlarini ko'rish            |
| Diplom bekor qilish       | Har qanday diplomni bekor qilish mumkin               |
| Universitetlar boshqarish | Yangi universitet qo'shish, faollashtirish/to'xtatish |
| Foydalanuvchilar          | Barcha foydalanuvchilarni ko'rish va yaratish         |
| Audit log                 | Barcha harakatlar tarixini ko'rish                    |

> **Muhim:** Vazirlik xodimi diplom chiqarish yoki tahrirlash huquqiga ega EMAS. Bu faqat nazorat roli hisoblanadi.

---

## 7. UNIVERSITY_ADMIN — Universitet administratori

**Login:** `admin@buxdu.uz` / `BuxDU123!@#`

Universitet administratori o'z universitetini to'liq boshqaradi. Chap menyu:

```
Dashboard
Diplomlar
─────────────
Universitet
Foydalanuvchilar
```

### 7.1 Dashboard

Faqat **o'z universitetining** statistikasi ko'rsatiladi — diplomlar soni, holatlar.

### 7.2 Diplomlar (`/dashboard/diplomas`)

O'z universitetining diplomlarini boshqarish:

#### Yangi diplom chiqarish (`/dashboard/diplomas/create`)

1. "Diplom chiqarish" tugmasini bosing
2. Formani to'ldiring:

| Maydon               | Tavsif                                          | Majburiy |
| -------------------- | ----------------------------------------------- | :------: |
| Diplom raqami        | Masalan: AA 0012345                             |    Ha    |
| Talaba F.I.O.        | To'liq ism, masalan: Aliyev Behruz Nodir o'g'li |    Ha    |
| Talaba PIN (JShShIR) | Shaxsiy identifikatsiya raqami                  |   Yo'q   |
| Daraja               | BACHELOR / MASTER / PHD / ASSOCIATE             |    Ha    |
| Ta'lim shakli        | KUNDUZGI / SIRTQI / KECHKI / MASOFAVIY          |    Ha    |
| Mutaxassislik        | Masalan: Informatika va axborot texnologiyalari |   Yo'q   |
| Fakultet             | Masalan: Fizika-matematika fakulteti            |   Yo'q   |
| Bitirish yili        | Masalan: 2024                                   |    Ha    |
| GPA                  | O'rtacha ball, masalan: 4.2                     |   Yo'q   |

3. "Saqlash" tugmasini bosing
4. Diplom `PENDING` holatida yaratiladi
5. Blockchain mavjud bo'lsa, avtomatik `ACTIVE` holatiga o'tadi

#### Diplom tahrirlash

1. Diplomlar ro'yxatidan diplomga bosing
2. Tahrirlash formasi ochiladi
3. Kerakli maydonlarni o'zgartiring va saqlang
4. Har bir o'zgarish **versiya tarixiga** yoziladi

#### Diplom bekor qilish

1. Diplom tafsiloti sahifasini oching
2. "Bekor qilish" tugmasini bosing
3. Sabab kiriting (masalan: "Soxta hujjat aniqlandi")
4. Tasdiqlang — diplom `REVOKED` holatiga o'tadi

#### Ommaviy import (batch)

API orqali bir nechta diplomni bir vaqtda yaratish:

```bash
curl -X POST http://localhost/api/v1/diplomas/batch \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '[
    {
      "diploma_number": "AA 0012345",
      "student_full_name": "Aliyev Behruz",
      "degree": "BACHELOR",
      "education_form": "KUNDUZGI",
      "graduation_year": 2024,
      "gpa": 4.2
    },
    {
      "diploma_number": "AA 0012346",
      "student_full_name": "Karimova Nilufar",
      "degree": "MASTER",
      "education_form": "KUNDUZGI",
      "graduation_year": 2024,
      "gpa": 4.8
    }
  ]'
```

#### Eksport

API orqali o'z universitetining barcha diplomlarini JSON formatida yuklab olish:

```bash
curl http://localhost/api/v1/diplomas/export/json \
  -H "Authorization: Bearer <TOKEN>" \
  -o diplomas_export.json
```

### 7.3 Universitet ma'lumotlari (`/dashboard/university`)

O'z universitetining ma'lumotlarini ko'rish:

- Nomi, kodi, manzili, telefoni, emaili, veb-sayti

### 7.4 Foydalanuvchilar (`/dashboard/users`)

Faqat o'z universitetining foydalanuvchilarini boshqarish:

- Yangi `UNIVERSITY_OPERATOR` yoki `UNIVERSITY_ADMIN` yaratish
- Mavjud foydalanuvchilarni ko'rish

---

## 8. UNIVERSITY_OPERATOR — Universitet registratori

**Login:** `operator@buxdu.uz` / `Operator123!@#`

Registrator kundalik diplom chiqarish ishlari uchun mo'ljallangan. Chap menyu:

```
Dashboard
Diplomlar
```

### Registrator imkoniyatlari

| Funksiya          | Tafsilot                                      |
| ----------------- | --------------------------------------------- |
| Dashboard         | O'z universitetining statistikasi             |
| Diplomlar ko'rish | O'z universitetining diplomlari               |
| Diplom chiqarish  | Yangi diplom yaratish (yuqoridagi forma)      |
| Diplom tahrirlash | Mavjud diplomni yangilash                     |
| Ommaviy import    | Bir nechta diplomni bir vaqtda yaratish (API) |
| Eksport           | Diplomlarni JSON formatida yuklab olish       |

> **Muhim:** Registrator diploma bekor qila OLMAYDI va foydalanuvchilar boshqaruvi sahifasi ko'rinmaydi.

---

## 9. API endpointlar ro'yxati

### Token olish (login)

```bash
# Login — token olish
curl -X POST http://localhost/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@blockdiploma.uz", "password": "Admin123!@#"}'

# Javob:
# {
#   "access_token": "eyJ...",
#   "refresh_token": "eyJ...",
#   "token_type": "bearer"
# }
```

Bundan keyin barcha so'rovlarda header qo'shing:

```
Authorization: Bearer <access_token>
```

### Autentifikatsiya

| Method | Endpoint                       | Tavsif                    |
| ------ | ------------------------------ | ------------------------- |
| POST   | `/api/v1/auth/login`           | Kirish                    |
| POST   | `/api/v1/auth/refresh`         | Token yangilash           |
| GET    | `/api/v1/auth/me`              | Joriy profil              |
| POST   | `/api/v1/auth/users`           | Foydalanuvchi yaratish    |
| GET    | `/api/v1/auth/users`           | Foydalanuvchilar ro'yxati |
| POST   | `/api/v1/auth/change-password` | Parolni o'zgartirish      |

### Diplomlar

| Method | Endpoint                        | Tavsif                    |
| ------ | ------------------------------- | ------------------------- |
| GET    | `/api/v1/diplomas`              | Ro'yxat (filtr, qidirish) |
| POST   | `/api/v1/diplomas`              | Yangi diplom yaratish     |
| POST   | `/api/v1/diplomas/batch`        | Ommaviy import            |
| GET    | `/api/v1/diplomas/export/json`  | JSON eksport              |
| GET    | `/api/v1/diplomas/{id}`         | Diplom tafsiloti          |
| PATCH  | `/api/v1/diplomas/{id}`         | Tahrirlash                |
| POST   | `/api/v1/diplomas/{id}/revoke`  | Bekor qilish              |
| GET    | `/api/v1/diplomas/{id}/history` | Versiyalar tarixi         |

### Tekshirish (ommaviy, autentifikatsiyasiz)

| Method | Endpoint                        | Tavsif                        |
| ------ | ------------------------------- | ----------------------------- |
| POST   | `/api/v1/verify/by-number`      | Raqam + kod orqali tekshirish |
| POST   | `/api/v1/verify/by-hash`        | Blockchain xesh orqali        |
| GET    | `/api/v1/verify/{diploma_hash}` | QR kod orqali (GET so'rov)    |

### Universitetlar

| Method | Endpoint                               | Tavsif         |
| ------ | -------------------------------------- | -------------- |
| GET    | `/api/v1/universities`                 | Ro'yxat        |
| POST   | `/api/v1/universities`                 | Qo'shish       |
| GET    | `/api/v1/universities/{id}`            | Tafsilot       |
| PATCH  | `/api/v1/universities/{id}`            | Tahrirlash     |
| POST   | `/api/v1/universities/{id}/deactivate` | To'xtatish     |
| POST   | `/api/v1/universities/{id}/reactivate` | Faollashtirish |

### Statistika

| Method | Endpoint                        | Tavsif                   |
| ------ | ------------------------------- | ------------------------ |
| GET    | `/api/v1/stats/public`          | Ommaviy statistika       |
| GET    | `/api/v1/stats/admin`           | Admin statistika         |
| GET    | `/api/v1/stats/university/{id}` | Universitet statistikasi |

### Admin

| Method | Endpoint                   | Tavsif        |
| ------ | -------------------------- | ------------- |
| GET    | `/api/v1/admin/audit-logs` | Audit jurnali |

### Tizim holati

| Method | Endpoint         | Tavsif                      |
| ------ | ---------------- | --------------------------- |
| GET    | `/api/v1/health` | Sog'liq tekshiruvi          |
| GET    | `/api/v1/ready`  | Barcha servislar tayyorligi |

---

## 10. Xatoliklarni bartaraf etish

### Servislar ishlamayapti

```bash
# Barcha konteynerlar holatini ko'rish
docker compose ps

# Muayyan servis logini ko'rish
docker compose logs backend --tail 50
docker compose logs frontend --tail 50

# Qayta ishga tushirish
docker compose down
docker compose up --build -d
```

### Ma'lumotlar bazasini tozalash va qayta boshlash

```bash
# DIQQAT: barcha ma'lumotlar o'chiriladi!
docker compose down -v
docker compose up --build -d
```

### Backend 502 xatosi

```bash
# Backend loglarini tekshiring
docker compose logs backend --tail 100

# Migratsiya muammosi bo'lishi mumkin
docker compose exec backend alembic upgrade head
```

### Frontend sahifa yuklanmayapti

```bash
# Frontend loglarini tekshiring
docker compose logs frontend --tail 50

# Qayta build qiling
docker compose up frontend --build -d
```

### Parolni unutdingiz

Development muhitda yuqoridagi test foydalanuvchilar avtomatik yaratiladi. Ma'lumotlar bazasini tozalab qayta ishga tushirsangiz, dastlabki holatga qaytadi:

```bash
make clean
make up
```

### Swagger UI orqali API test qilish

1. http://localhost/docs sahifasini oching
2. "Authorize" tugmasini bosing
3. Token kiriting (login endpointdan olingan `access_token`)
4. Har qanday endpointni interaktiv test qiling

---

## Qisqacha xulosa

| Foydalanuvchi           | Asosiy vazifasi                                      |
| ----------------------- | ---------------------------------------------------- |
| **SUPER_ADMIN**         | Butun tizimni boshqarish, universitetlar va audit    |
| **MINISTRY**            | Nazorat, diplom bekor qilish, universitetlar         |
| **UNIVERSITY_ADMIN**    | O'z universitetini boshqarish, diplom chiqarish      |
| **UNIVERSITY_OPERATOR** | Kundalik diplom chiqarish va tahrirlash              |
| **Oddiy foydalanuvchi** | http://localhost/verify sahifasida diplom tekshirish |
