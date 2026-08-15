# Sprint 5 Completed — Frontend Public Portal & Authentication UI

**Sprint Duration:** Sprint 5 of 7
**Status:** COMPLETED

## Overview

Built the complete public-facing frontend: professional landing page, diploma verification page with search and result display, login page, public statistics. Set up Zustand stores for auth and verification state. Integrated with the backend API. Wrote component tests. After this sprint, any person can visit the site, verify a diploma, and see results. University staff can log in.

## Pages & URLs

| URL                                    | Page         | Description                                                |
| -------------------------------------- | ------------ | ---------------------------------------------------------- |
| `/`                                    | HomePage     | Landing page with hero, features, how-it-works, stats, CTA |
| `/verify`                              | VerifyPage   | Diploma verification with search form and results          |
| `/verify?number=AA+0012345&code=BUXDU` | VerifyPage   | Auto-fill and auto-search                                  |
| `/login`                               | LoginPage    | Staff authentication form                                  |
| `*`                                    | NotFoundPage | 404 page with FileQuestion icon                            |

## Component Hierarchy

```
App
├── BrowserRouter
│   └── AppRoutes (calls authStore.initialize on mount)
│       └── Routes
│           └── Route (RootLayout with Outlet)
│               ├── Route / → HomePage
│               │   ├── HeroSection (search form → /verify)
│               │   ├── FeaturesSection (3 cards)
│               │   ├── HowItWorksSection (3 steps)
│               │   ├── StatsSection (API stats with animated counters)
│               │   └── CTASection (gradient banner)
│               ├── Route /verify → VerifyPage
│               │   ├── SearchForm (2 tabs: number/hash)
│               │   └── VerificationResult
│               │       ├── ResultSuccess (green banner, diploma details, BlockchainProof)
│               │       ├── ResultRevoked (red banner, grayed details)
│               │       └── ResultNotFound (warning + tips)
│               ├── Route /login → LoginPage
│               │   └── LoginForm (email/password with eye toggle)
│               └── Route * → NotFoundPage
```

## Store Architecture

### Auth Store (`store/auth.ts`)

- **State:** user, isAuthenticated, isLoading, error
- **Actions:** login, logout, loadProfile, initialize, clearError
- **Flow:** login → store tokens → load profile → set authenticated
- **Init:** On app mount, checks existing token, attempts profile load with refresh fallback

### Verification Store (`store/verification.ts`)

- **State:** result, isLoading, error, searchHistory (last 10)
- **Actions:** verifyByNumber, verifyByHash, clearResult, clearError
- **Flow:** set loading → API call → store result + history entry

## API Integration Points

| Endpoint                 | Module                | Used By                       |
| ------------------------ | --------------------- | ----------------------------- |
| POST `/auth/login`       | `api/auth.ts`         | Auth store                    |
| POST `/auth/refresh`     | `api/auth.ts`         | Auth store, Axios interceptor |
| GET `/auth/me`           | `api/auth.ts`         | Auth store                    |
| POST `/verify/by-number` | `api/verification.ts` | Verification store            |
| POST `/verify/by-hash`   | `api/verification.ts` | Verification store            |
| GET `/verify/{hash}`     | `api/verification.ts` | Verification store            |
| GET `/stats/public`      | `api/stats.ts`        | StatsSection                  |

### Axios Interceptor

- Auto-attaches Bearer token from localStorage
- On 401: queues requests, attempts token refresh, retries failed queue
- Excludes `/auth/login` and `/auth/refresh` from retry logic
- Redirects to `/login` on refresh failure

## Design System Summary

### Colors

- **Primary:** Deep blue (#1e3a5f = primary-700), scale from primary-50 to primary-900
- **Secondary:** Gold (#c5a54e = secondary-500), scale from secondary-50 to secondary-900

### UI Components (11 total)

- Button (5 variants: primary/secondary/outline/ghost/danger, 3 sizes)
- Input (label, error, helperText, leftIcon, rightIcon)
- Card (Card, CardHeader, CardBody, CardFooter)
- Badge (5 variants: success/warning/error/info/neutral)
- Spinner (3 sizes with role="status")
- Modal (portal-based)
- Select (native with label/error)
- Alert (4 variants: info/success/warning/error with optional close)
- Skeleton (pulsing placeholder)
- Container (4 sizes: sm/md/lg/xl)
- Divider (horizontal line)

### Layout

- Header: auth-aware, mobile hamburger menu, user dropdown with role badge
- Footer: 3-column (about, links, contact), dark blue bg
- RootLayout: uses React Router `<Outlet />` pattern

### Typography & Language

- All UI text in Uzbek (Latin script)
- English only for technical terms (Blockchain, IPFS, Transaction Hash)
- Font-mono for blockchain hashes (font-mono-hash class)

## Files Created/Modified

### New Files (22)

- `src/api/auth.ts` — Auth API functions
- `src/api/verification.ts` — Verification API functions
- `src/api/stats.ts` — Stats API functions
- `src/store/auth.ts` — Zustand auth store
- `src/store/verification.ts` — Zustand verification store
- `src/utils/format.ts` — Date, number, label formatters
- `src/utils/validation.ts` — Diploma/hash validators
- `src/hooks/useAuth.ts` — Auth convenience hook
- `src/hooks/useDocumentTitle.ts` — Document title hook
- `src/components/ui/Select.tsx` — Native select component
- `src/components/ui/Alert.tsx` — Alert component
- `src/components/ui/Skeleton.tsx` — Loading skeleton
- `src/components/ui/Container.tsx` — Centered container
- `src/components/ui/Divider.tsx` — Divider line
- `src/components/home/HeroSection.tsx` — Hero with inline search
- `src/components/home/FeaturesSection.tsx` — 3 feature cards
- `src/components/home/HowItWorksSection.tsx` — 3-step process
- `src/components/home/StatsSection.tsx` — Live stats with animated counters
- `src/components/home/CTASection.tsx` — Call to action
- `src/components/verification/SearchForm.tsx` — Tabbed search (number/hash)
- `src/components/verification/VerificationResult.tsx` — Result router
- `src/components/verification/ResultSuccess.tsx` — Green success display
- `src/components/verification/ResultRevoked.tsx` — Red revoked display
- `src/components/verification/ResultNotFound.tsx` — Not found with tips
- `src/components/verification/BlockchainProof.tsx` — Tx hash, IPFS, copy button
- `src/components/auth/LoginForm.tsx` — Email/password with eye toggle
- `src/pages/LoginPage.tsx` — Login page with redirect

### Modified Files (7)

- `src/types/index.ts` — Complete type definitions
- `src/api/client.ts` — Token refresh interceptor
- `src/components/layout/Header.tsx` — Auth-aware with mobile menu
- `src/components/layout/Footer.tsx` — 3-column professional
- `src/components/layout/RootLayout.tsx` — Outlet pattern
- `src/pages/HomePage.tsx` — Composed from 5 sections
- `src/pages/VerifyPage.tsx` — Full verification with SearchForm + results
- `src/pages/NotFoundPage.tsx` — FileQuestion icon, useDocumentTitle
- `src/App.tsx` — Route+Outlet pattern with auth initialization
- `src/index.css` — Animations, hero-wave, font-mono-hash
- `tailwind.config.ts` — fade-in-up animation

## Test Coverage

**56 tests across 10 test files — all passing**

| Test File                     | Tests | Description                              |
| ----------------------------- | ----- | ---------------------------------------- |
| `SearchForm.test.tsx`         | 10    | Tab switching, validation, API calls     |
| `VerificationResult.test.tsx` | 8     | Loading, routing to sub-components       |
| `LoginForm.test.tsx`          | 6     | Validation, credentials, password toggle |
| `Header.test.tsx`             | 5     | Logo, auth states, mobile menu           |
| `HomePage.test.tsx`           | 5     | All 5 sections render                    |
| `VerifyPage.test.tsx`         | 5     | Title, form, layout                      |
| `LoginPage.test.tsx`          | 2     | Heading, staff note                      |
| `auth.test.ts`                | 6     | Store state, login, logout, initialize   |
| `verification.test.ts`        | 5     | Store state, verify, clear               |
| `App.test.tsx`                | 4     | Renders, hero, logo, nav links           |

## Known Limitations

1. **No QR code scanning** — Will be added in Sprint 6
2. **No dashboard pages** — Routes prepared, pages in Sprint 6
3. **Token refresh race condition** — Queue handles concurrent requests but edge cases exist
4. **Stats may show 0** if backend stats endpoint not yet deployed
5. **No form field autofocus** — Accessibility enhancement for Sprint 6
6. **act() warnings** in App.test.tsx from StatsSection async state updates (cosmetic, tests pass)

## Sprint 6 Preview

Sprint 6 focuses on the **University Dashboard**:

- Protected routes with role-based access
- Dashboard layout with sidebar navigation
- Diploma management (list, create, view details)
- University profile management
- Diploma issuance workflow with blockchain submission
- Bulk operations
- Dashboard component tests
