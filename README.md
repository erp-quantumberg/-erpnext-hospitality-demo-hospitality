# Demo Hospitality

A **Frappe v16 app** (`app_name = "demo_hospitality"`, `app_title = "Demo Hospitality"`, version `0.1.0`, MIT) that sits on top of **Kamra PMS** (`apps/kamra`, Apache-2.0, v2.8.4) and **`hospitality_custom`**. It is **not** a hotel PMS itself and **not** a replacement for Kamra's branding, URL alias, or login. Everything it does lives in `apps/demo_hospitality`; `apps/kamra`, `apps/custom_login`, `apps/hospitality_custom`, and every other app are never modified.

**Publisher:** Vaibhav Hirgond. **Repository app folder:** `demo_hospitality` (installed folder name from `app_name`). **Required apps:** `["kamra", "hospitality_custom"]`. **Install order:** `payments → kamra → hospitality_custom → demo_hospitality` (and optional `custom_login`, after `hospitality_custom`, for branded `/login`). `before_install` refuses install if `kamra` or `hospitality_custom` can't be found; `after_install` calls `create_demo_users()` **only if** `demo_hospitality_enabled` is on.

**App description:** "Quantumberg demo landing page and demo login for the Kamra-based hospitality platform."

---

## 1. What it is for

`demo_hospitality` turns a **disposable, throwaway Kamra site** into a sales / sandbox / training demo:

1. **Public landing page at `/`** (`website_route_rules` `/`→`demo_hospitality`, `home_page="demo_hospitality"`, minimal standalone shell + Vue 3 app, `no_cache`): a Quantumberg-branded marketing page (hero, features, explore grid, CTA, footer) that links guests/staff into Kamra. It **never** shows demo credentials; the boot payload carries only hero/gallery metadata and the contact URL.
2. **One-tap demo login at `/demo-login`** (`website_route_rules` `/demo-login`→`demo-login`, minimal standalone shell + Vue 3 app, `no-store`, `Pragma: no-cache`): six fixed demo roles, each signing in server-side; a "basic `/login`" fallback when off; redirect back to the app. The boot payload carries only `role_id`/`label`, never demo emails or passwords.
3. **Demo account seeding**: creates/updates exactly six demo Frappe users + one `User Permission`, restricted to a `Quantumberg Demo Palace` property (or first `Property`), reversible by disabling; never on a real hotel site.
4. **Safe logout → `/demo-login`** for the six demo accounts, with a short-lived marker cookie, login-alias redirect, and rate limiting.
5. **Kamra + `hospitality_custom` glue**: leaves `/login` to `custom_login`; reads `hospitality_custom.alias_disabled()` to choose `/qdynamics-hospitality` vs `/kamra`; `_deep_display_path` re-attaches `redirect-to`; never injects demo buttons into `/login`.

Everything is gated by one site flag `demo_hospitality_enabled`, which is **off by default** (`demo_enabled()` requires the key to exist and not be an off-value).

---

## 2. Hard safety rules (never relax)

- **Only ever enable on a disposable demo site.** `demo_hospitality_enabled` must **never** be set on a site containing real hotel data or reachable by untrusted people. When off, no demo accounts, no demo roles returned, `/demo-login`→`/login`, nothing seeded.
- **Off-values** (`is_off_value`/`_is_off_value`, case-insensitive): `None`, missing, `0`, `0.0`, `"0"`, `""`, `"false"`, `"no"`, `"off"`, `False`. Missing or off = app off. Any other value = on (still only enable on demos).
- **`set-config` reads `frappe/installer.py::update_site_config`** (not re-stated semantics; just Frappe's own): value `"0"→0`, `"1"→1`, `"false"→False`, `"true"→True`, `"None"` removes the key; `--parse` `ast.literal_eval`. The flag itself reads `frappe.local.conf`, falls back `False` when `conf is None`.
- **No secrets are printed.** This README and the app never print passwords, keys, cookies, or session secrets. Demo passwords live **only** in `demo_hospitality/accounts.py` (`DEMO_ACCOUNTS`) and are applied server-side; they are not echoed by endpoints, logs, or docs. `get_demo_accounts` *does* return demo passwords to an allow-guest endpoint, but **only when `demo_hospitality_enabled` is on** on a demo site (Kamra-parity one-tap login; see §7), never otherwise, and only for the six fixed demo accounts. `get_demo_roles` returns only `role_id`, `label`, `capability`. `demo_login` does not log passwords. **No real credentials; no non-demo account is ever touched.**
- **`demo_login` hardening:** `@frappe.whitelist(allow_guest=True)` + `@rate_limit(limit=10, seconds=60)`; only the six known `role_id`s; `PermissionError` if disabled / unknown role; `ValidationError` if not seeded; `manager.login_as(email)` then `frappe.db.commit()`; redirect `/qdynamics-hospitality` (or `/kamra` if `alias_disabled()`).
- **`validate_redirect_target`** for `/demo-login` `redirect-to`/`redirect_to`: `MAX_REDIRECT_LENGTH=2048`; rejects non-string/empty, `%2f`/`%5c`, not starting `/`, `//`, backslash (`\\`), `unquote` failure, decoded `\\`/`//`, `http:`/`https:`/`javascript:`, anything not `/qdynamics-hospitality` or `/kamra` (exact or `/...`); falls back `default_redirect_target()` (`/qdynamics-hospitality`, or `/kamra` if `alias_disabled()`).
- **`block_hotel_admin_desk`** (`before_request`): the **`gm@demo.local`** (Hotel Admin demo) user gets `frappe.PermissionError` on `/desk`, `/app`, `/app/...`. (`Hotel Admin` role normally has Desk; this is enforced only for this one demo user, in-app, not by Kamra.)
- **Hotel Admin demo = `Website User`, no API key.** `gm@demo.local` is created `user_type="Website User"`, `api_key=""`, and `frappe.db.set_value(...,"user_type","Website User")`. Others `System User`. `send_welcome_email=0`. Roles reset each run; `User Permission` `allow=Property`, `apply_to_all_doctypes=1`, `for_value=<demo property>`.
- **No Kamra edits.** It calls Kamra APIs (`LoginManager`, `Property`, `User`, `User Permission`, `frappe.whitelist`), reads `kamra`/`hospitality_custom`, and can call optional `kamra.scripts.seed_demo.execute` / `kamra.scripts.seed_users.execute` (Kamra's own idempotent seeds, **not run here**). It patches/re-serves no Kamra code. No `apps/kamra` file is created/edited. 
- **No DB writes happen by installing the app** unless `demo_hospitality_enabled` is on at `after_install`. `create_demo_users`/`remove_demo_users` themselves write (that's their purpose) but require `demo_enabled()`.
- **No `set-config`, `migrate`, `install-app`, `bench build`, `bench restart`, `git add/commit/push`, … are run by the app.** (Documented commands are for the user.)

---

## 3. Feature inventory

### Landing page `/`
- `www/demo_hospitality.py::get_context`, `www/demo_hospitality.html`, `frontend/src/landing/`, `frontend/src/components/landing/`. **Minimal standalone shell** (`#demo-landing` root, `#demo-boot` JSON, versioned module JS/CSS, `<noscript>` fallback, no `{% extends %}`). No Frappe navbar, no "Home / Login" breadcrumb, no "Powered by ERPNext", no web container/grey box. Full-bleed header/hero/CTA/footer, `max-width:1280px`.
- `context.title = "Quantumberg Hospitality | Demo"`, `context.description = "Explore a live Quantumberg hospitality sample hotel: reservations, folios, GST billing, housekeeping, restaurant POS and revenue reporting."`, `no_cache=1`, `context.no_cache`.
- **Hero** `hero-dashboard` image (`find_screen_image`, `.png`/`.webp`, case-insensitive, `FALLBACK_SIZE=(1600,1000)`, `image_size`/`_png_size`/`_webp_size` reads real PNG/WebP header, `@lru_cache(maxsize=256)`, `hero_asset_version=mtime`, `hero_width/height`, placeholder fallback). 
- **Explore grid tiles** (`context.tiles`, 10): `tape-chart`, `direct-booking`, `reservation-360`, `gst-invoice`, `reports`, `guest-journey`, `restaurant-pos`, `housekeeping-laundry`, `laundry-console`, `self-checkin`. Each has `name`, `title`, `description`, `staff_route`, `guest_route`, `file_name`, `file_exists`, `width`, `height`, `asset_version`. Staff routes go to **`/qdynamics-hospitality/...`** (`/calendar`, `/reservations`, `/billing`, `/reports`, `/guests`, `/pos`, `/housekeeping-board`, `/laundry`); guest routes `/kamra/book`, `/kamra/checkin`. Image `?v=` cache version = `mtime`. Bootstrap JSON is HTML-escaped (`<` → `\u003c`).
- **Logos:** `quantumberg-mark.png` (446×461), `quantumberg-logo.png` (1307×312), `quantumberg-logo-520.png` (520×124); header/footer logos link `/`, accessible name "Quantumberg Hospitality, back to top"; landing Home links scroll to top, clear hash, focus main heading; visible focus style. `public/images/README.txt`, `public/images/screens/`. 
- **No demo table on landing** (§1). 

### `/demo-login`
- `www/demo_login.py::get_context`, `www/demo-login.html`, `frontend/src/login/`, `frontend/src/components/login/`. **Minimal standalone shell**. `Cache-Control: no-store`, `Pragma: no-cache`, `no_cache`. 
- **Six role cards** (`DEMO_ACCOUNTS`): boot exposes only `role_id`, `label`; full `capability`/`email` stay server-side. **Typed credentials POST** + **role buttons**. `context.boot`/`boot_json` also carry `csrf_token` and validated `redirect_target`. `quantumberg-logo-520.png` `width`/`height`/`srcset`/`?v=`. 
- **Login hook `on_login=demo_hospitality.demo.mark_demo_login`.** Server-side sets `demo_hospitality_session=1`, `max_age=14400` (4h), `samesite="Lax"`, `Path=/`, for the six demo emails; **non-demo** logged-in user clears it; Guest untouched; `cookie_manager`. 
- **Sign-out returns to `/demo-login`** (`redirect_demo_login` `before_request`, plus cached-JS-independent server marker from `mark_demo_login`). `_demo_login_paths=("/login","/kamra/login","/qdynamics-hospitality/login")`, GET only, Guest only, `demo_enabled`, marker `demo_hospitality_session=1`, `_demo_logout_pending` cache `demo_hospitality_logout_pending` (`expires`, `expires_in_sec=5`) + `_is_login_duplicate` (Referer ends `/login`, strip query + trailing `/`). Target `/demo-login`, or `/demo-login?redirect-to=<kept deep display path>`; `kept=_deep_display_path(redirect-to)` (only `/qdynamics-hospitality...`, not root `/qdynamics-hospitality`/`/kamra`). Clears marker `Set-Cookie ...Max-Age=0; SameSite=Lax`. 
- **`/demo-login` flag off:** `demo_enabled()` false → `302 /login` + original `query_string`, no demo creds. Non-Guest already logged in → `302` to validated target. 
- **`/login` not touched:** no `web_include_*`, no injected buttons; `/login` owned by `custom_login` + `hospitality_custom`. `/kamra/login` + `/qdynamics-hospitality/login`→`/login?redirect-to=...` by `hospitality_custom`; this app only uses that in `_demo_login_paths`. 
- **`default_redirect_target`** + `alias_disabled()`. The Vue login app resolves the validated target client-side; `Cache-Control` is set server-side. **Redirect safety** §2. 

### Public APIs (`frappe.whitelist(allow_guest=True)`)
| Method | Returns |
|---|---|
| `demo_hospitality.api.get_demo_roles` | `[]` if off; else `[{role_id,label,capability}]`. |
| `demo_hospitality.api.demo_login(role_id)` | `accounts_api.demo_login`. `@rate_limit(10,60)`. |
| `demo_hospitality.accounts_api.get_demo_accounts` | `[]` if off; else `[{role_id,label,email,password,capability}]` for the six fixed accounts only (demo site only; see §2). |
| `demo_hospitality.accounts_api.demo_login(role_id)` | see above; `@rate_limit(10,60)`. |
| `demo_hospitality.accounts_api.fresh_accounts` | reload `demo_hospitality.accounts`.DEMO_ACCOUNTS; `find_account`. |
| `demo_hospitality.accounts_api.is_off_value` / `demo_enabled` / `find_account`. | helpers. |

### Account seeding (`demo_hospitality.demo`, requires `demo_hospitality_enabled`)
- `create_demo_users()`: creates/updates exactly six users; `enabled=1`; resets roles; `System User` (or `Website User` for `gm@demo.local`); `send_welcome_email=0`; `update_password(...logout_all_sessions=False)`; `gm@...` `api_key=""`; **`User Permission` `Property`→`Quantumberg Demo Palace`** (or first `Property`, else `frappe.throw("The demo property is not available.")`, `DoesNotExistError`-safe `get_property_name`); `frappe.db.commit()`; returns `{created,updated,property}`. `after_install` calls it only if `demo_enabled()`. 
- `remove_demo_users()`: `enabled=0`, delete `User Permission` `allow=Property`, commit, `{disabled}`; not uninstall. 
- **`get_property_name()`** `Quantumberg Demo Palace` then any first `Property`. 

### Six demo accounts (`demo_hospitality/accounts.py::DEMO_ACCOUNTS`, `role_id`,`label`,`email`,`full_name`,`roles`,`capability`; passwords only here, never printed)
| role_id | Label | Full name | Frappe roles | Capability |
|---|---|---|---|---|
| `system-admin` | System Admin | Demo System Admin | `System Manager` | Platform setup and all technical workspace settings |
| `hotel-admin` | Hotel Admin | Demo Hotel Admin | `Hotel Admin` | Property operations, revenue and finance |
| `front-desk` | Front Desk | Demo Front Desk | `Front Desk` | Reservations, guest profiles and room operations |
| `revenue` | Revenue | Demo Revenue | `Revenue Manager`, `Front Desk` | Rate plans, seasons, vouchers and packages |
| `finance` | Finance | Demo Finance | `Finance` | Folios, tills and financial reports |
| `housekeeping` | Housekeeping | Demo Housekeeping | `Housekeeping` | Room status and housekeeping tasks |

Each linked to `Quantumberg Demo Palace`. `gm@demo.local` `Website User`, no API key, no Desk. **Kamra v2.8.3 note in existing docs** (this app itself targets Kamra v2.8.4 in our bench; Kamra's own `kamra_demo_mode` one-tap `/login` is separate and NOT used; no role buttons injected on `/login`).

### Kamra demo data seeding (optional, Kamra's own, not run here)
```
bench --site demo.localhost execute kamra.scripts.seed_demo.execute   # idempotent, seeds Quantumberg Demo Palace + roles
bench --site demo.localhost execute kamra.scripts.seed_users.execute  # idempotent
```
Then `create_demo_users`. Command shape `UNTESTED` on a real site.

### `hospitality_custom` interop
`alias_disabled()`→`/qdynamics-hospitality` vs `/kamra`. `/qdynamics-hospitality` target. `_deep_display_path`. Reads only; never edits `hospitality_custom`. 

### Styling
All styling lives in Vue templates as Tailwind utility classes, scoped under `#demo-landing` / `#demo-login`. `frontend/src/landing/style.css` and `frontend/src/login/style.css` import Tailwind v4 plus app theme tokens (`--background-image-q: linear-gradient(105deg,#453D89,#C8499A)`). Vite 6 builds `frontend/` into `public/frontend/assets/` with stable names (`landing.js/css`, `demo-login.js/css`, hashed `vendor-*.js`/`boot-*.js`); `frontend/scripts/scope-css.cjs` scopes and minifies the two entry stylesheets. Templates reference the built files with content-hash `?v=` from `frontend_assets.py`; runtime needs no Node. Rebuild with `cd frontend && npm install && npm run build`. 

---

## 4. Routing & hooks (exact `hooks.py`)

- `app_name`, `app_title`, `app_publisher`, `app_description`, `app_email`, `app_license="mit"`, `required_apps=["kamra","hospitality_custom"]`.
- `home_page="demo_hospitality"`. `website_route_rules=[{"from_route":"/","to_route":"demo_hospitality"},{"from_route":"/demo-login","to_route":"demo-login"}]`.
- `before_install="demo_hospitality.install.before_install"`, `after_install="demo_hospitality.install.after_install"`. `install.py` checks `kamra` + `hospitality_custom`; `after_install`→`create_demo_users` if `demo_enabled`.
- `before_request=["demo_hospitality.demo.block_hotel_admin_desk","demo_hospitality.demo.redirect_demo_login"]`. `on_login=["demo_hospitality.demo.mark_demo_login"]`. 
- **No** `app_include_*`, `web_include_*`, `doc_events`, `scheduler_events`, `permission_query_conditions`, `has_permission`, `override_*`, `boot_session`, `after_request`, `page_js`, `doctype_*`, `notification_config`, `auth_hooks`, `user_data_fields`, `ignore_links_on_delete`, `before/after_uninstall`, `jinja`, `website_generators`, `importable_doctypes`, `add_to_apps_screen`, `role_home_page`. The huge commented boilerplate in `hooks.py` is inert. 

### Module layout (`demo_hospitality/`)
`__init__.py`, `hooks.py`, `accounts.py`, `accounts_api.py`, `api.py`, `demo.py`, `install.py`, `frontend_assets.py`, `modules.txt`, `patches.txt`, `patches/`, `config/`, `templates/`, `www/` (`demo-login.html`,`demo-login`,`demo_hospitality.html`,`demo_hospitality.py`,`demo_login.py`), `public/` (`frontend/assets`,`images`), `frontend/` (Vue 3 + Vite source), `tests/`, `demo_hospitality/` (nested data), `license.txt`, `pyproject.toml`. **Only** Python `frappe` conventions; **no** `apps/kamra` edits. 

---

## 5. Configuration

Single flag `demo_hospitality_enabled`. Off-values §2. Not set anywhere by the app. Recommended only on disposable demo sites.

```bash
bench --site demo.localhost set-config demo_hospitality_enabled 1          # enable
bench --site demo.localhost set-config demo_hospitality_enabled true
bench --site demo.localhost execute demo_hospitality.demo.create_demo_users
bench --site demo.localhost clear-cache
bench --site demo.localhost clear-website-cache
# disable + cleanup:
bench --site demo.localhost execute demo_hospitality.demo.remove_demo_users
bench --site demo.localhost set-config demo_hospitality_enabled 0
```
`set-config` reads `frappe/installer.py`. (`set-config` itself is not run by this app; examples for you.)

**Restart** bench to reload Python hooks; `clear-cache`/`clear-website-cache` for caches + versioned assets; hard reload. `no-store`. 

---

## 6. Requirements & installation

Python `>=3.10` (`requires-python`, Frappe v16 requirement). Frappe v16. `kamra` + `hospitality_custom` (+ `payments`, + optional `custom_login`). MIT. 

```bash
bench get-app <demo_hospitality-repo>
bench --site demo.localhost install-app demo_hospitality
bench build --app demo_hospitality        # optional app asset build; NOT Kamra; NOT required for runtime
bench --site demo.localhost set-config demo_hospitality_enabled 1
bench --site demo.localhost execute demo_hospitality.demo.create_demo_users
```
(Documented; not executed here. `bench build` restriction in our Task-17 session does not apply to your own deployment; Kamra itself must not be rebuilt.) 

---

## 7. Security & limitations

- Demo site only. `demo_hospitality_enabled` default off. `get_demo_accounts` exposes only fixed demo creds on an enabled demo site; `@rate_limit`; no real accounts; no secrets printed. `demo_login` rate-limited; `login_as`. 
- `block_hotel_admin_desk` `gm@demo.local` only. 
- `redirect-to` strict allowlist §2. `no-store`. 
- `Kamra`/`Kamra PMS`/`Kamra Agent` Apache-2.0 trademarks; this app uses no Kamra mark; "Kamra project"→`https://github.com/Kamra-PMS/kamra-pms` `noopener noreferrer`. "Quantumberg" branding via `hospitality_custom`. 
- **UNTESTED** here: `create_demo_users`/`remove_demo_users` on a real site (command shape), Kamra `seed_*` on a real site, `set-config`, `migrate`, `install-app`, `bench build`, production, `kamra_demo_mode`. 

---

## 8. Tests

```
# Python unit (no DB)
cd ~/frappe-v16/frappe-bench
PYTHONPATH=apps env/bin/python -m unittest discover -s apps/demo_hospitality/demo_hospitality/tests -p 'test_*.py' -v

# Vue component/unit tests
cd apps/demo_hospitality/frontend
npx vitest run
```
`tests/test_demo_hospitality.py` covers shell/bootstrap structure, secret exclusion, redirect guards, hooks and account constants. `frontend/tests/` covers components, boot parsing, sign-in and redirect validation. `tests/browser/test_role_clicks.js` is an optional live six-role click test against a running server port (it needs a seeded demo site). **No real booking/no DB write in unit tests.** 

---

## 9. Changelog

`0.1.0` landing + guarded creds + seed hooks. `0.1.1` gradient buttons, remove `/login` injection, logout→`/demo-login`, Kamra link, unit tests. `0.1.2` server `on_login` `demo_hospitality_session`, clear on non-demo, asset `?v=`, back-to-top logos `/`, focus, `quantumberg-logo-520.png` `srcset`, jsdom/browser tests. `0.2.0` Vue 3 conversion of `/` and `/demo-login` (minimal shell + `#demo-boot` JSON, versioned Vite assets, `<noscript>`), new bot/bubble hero CTA, demo-account boot sanitisation, scoped Tailwind-only styles. 

---

## 10. Licence

MIT (`license.txt`, `pyproject.toml app_license="mit"`). Kamra PMS Apache-2.0. Kamra marks per Kamra. 

---

## Notes on scope

This README documents `apps/demo_hospitality` exactly as present; it does not change app behavior. `apps/kamra`, `apps/custom_login`, `apps/hospitality_custom`, and other apps are not modified. 
