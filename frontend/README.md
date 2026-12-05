# demo_hospitality frontend (Vue 3 + Vite + Tailwind v4)

Two-entry Vue 3 re-implementation of the two standalone public pages. **Not wired into
the server shells in this run** (see `FINAL_REPORT20.md`); the server still renders the
original Jinja pages. This package builds a complete, reproducible bundle.

## Stack (exact pins, no `^`/`~`)

- vue `3.5.22`
- vite `6.3.6`
- @vitejs/plugin-vue `5.2.4`
- tailwindcss `4.3.4`
- @tailwindcss/postcss `4.3.4`
- postcss `8.5.6`
- lightningcss `1.33.0`
- vitest `3.2.4`
- @vue/test-utils `2.4.6`
- jsdom `26.1.0`

## Entries

- `src/landing/main.js` → mounts `#demo-landing`, `src/landing/LandingApp.vue`
- `src/login/main.js` → mounts `#demo-login`, `src/login/LoginApp.vue`

## Boot data

Server passes `#demo-boot` JSON. `src/lib/boot.js` reads it readonly. Keys:
`demo_enabled`, `demo_accounts` (**only `role_id` + `label`; never credentials**),
`redirect_target`, `csrf_token`, landing `contact_url`, `hero_*`, `bot_*`, `bubble_*`, `tiles`.
`csrf_token` is sent as `X-Frappe-CSRF-Token` + `csrf_token`; it is not a secret stored in the bundle.

## Composables (`src/lib`)

- `boot.js` `readBootData` / `useBootData`
- `redirect.js` `validateRedirect` / `cleanRedirectQuery` / `resolveRedirectTarget` (mirrors Python `validate_redirect_target`; server remains authority)
- `scroll.js` `useScrollToTop` (scroll-to-top, clear hash, focus `#main-heading`, reduced-motion aware)
- `signin.js` `postForm` / `useSignIn` (`/api/method/login`, `/api/method/demo_hospitality.accounts_api.demo_login`, `location.replace`, same-origin)

## Build

```bash
npm ci                 # exact lockfile; registry required
npm run build          # vite build && node scripts/scope-css.cjs
```

- `base=/assets/demo_hospitality/frontend/`
- outDir `../demo_hospitality/public/frontend`, `emptyOutDir`, no sourcemaps, stable unhashed names
- `assets/{landing,demo-login}.js`, `assets/{landing,demo-login}.css`, `assets/vendor.js`, `assets/boot.js`
- no `*.bundle.*` (so Frappe esbuild `**/*.bundle.*` cannot re-process)
- **not** `bench build`
- `scripts/scope-css.cjs` scopes every selector under `#demo-landing` / `#demo-login` (no unscoped html/body/*; keyframes preserved), then lightningcss minify
- **Tailwind only**: no old `public/css`, no Vue scoped styles, no extra component CSS, no `@apply`, preflight disabled; `@config important` + `@source`; minimal base reset only
- Python versions assets (`demo_hospitality.frontend_assets.frontend_asset_version`, sha256, `?v=`)

## Tests

```bash
npm test   # vitest run (tests/**/*.test.js, jsdom)
```

Coverage: `redirect`, `signin`, `boot`, `scroll`, `components` (LandingApp/LoginApp structure, six roles, toggle, no-JS hooks).

> Environment note: in the authoring sandbox `node node_modules/vite/bin/vite.js build` + `node scripts/scope-css.cjs` is used directly because `npm` itself and `vitest` hang there; the `npm` scripts are correct for a normal Node install. Build reproducibility (two identical SHA-256 builds) was verified. See `FINAL_REPORT20.md`.

## Server (not converted in this run)

`www/demo_hospitality.html`, `www/demo-login.html`, `www/demo_hospitality.py`, `www/demo_login.py`, `hooks.py` are unchanged (original Jinja, server contract, 302/no-store, flag-off, validator, `demo_enabled`, no credentials in HTML). `frontend_assets.py` exists for `?v=`. Conversion recipe in `FINAL_REPORT20.md`.
