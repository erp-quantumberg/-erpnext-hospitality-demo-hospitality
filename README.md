# Demo Hospitality

Demo Hospitality provides a Quantumberg-branded public landing page and the demo credentials layer for a Kamra PMS demo site. It does not replace the branding, URL alias or login implementation already supplied by `hospitality_custom`.

## Requirements

Install applications in this order:

1. `payments`
2. `kamra`
3. `hospitality_custom`
4. `demo_hospitality`

`demo_hospitality` declares `kamra` and `hospitality_custom` as required apps and stops at before-install if either package is unavailable.

## Demo safety

Set the site flag only on a disposable demo site:

```bash
bench --site demo.localhost set-config demo_hospitality_enabled 1
```

For the current disposable site:

```bash
bench --site erpnext.localhost set-config demo_hospitality_enabled 1
bench --site erpnext.localhost execute demo_hospitality.demo.create_demo_users
```

The account creation command is verified against `erpnext.localhost` only as a demo operation. The flag and accounts must never be used on a real hotel site or on a site reachable by untrusted people.

## Demo accounts

| Role | Email | Full name |
| --- | --- | --- |
| System Admin | `admin@demo.local` | Demo System Admin |
| Hotel Admin | `gm@demo.local` | Demo Hotel Admin |
| Front Desk | `frontdesk@demo.local` | Demo Front Desk |
| Revenue | `revenue@demo.local` | Demo Revenue |
| Finance | `finance@demo.local` | Demo Finance |
| Housekeeping | `hk@demo.local` | Demo Housekeeping |

Passwords are defined only in `demo_hospitality/accounts.py`.

The accounts reproduce Kamra's role model: System Manager for System Admin, Hotel Admin for Hotel Admin, Front Desk for Front Desk, Revenue Manager plus Front Desk for Revenue, Finance for Finance, and Housekeeping for Housekeeping. Each account is linked to the `Quantumberg Demo Palace` property with an apply-to-all-doctypes User Permission.

The Hotel Admin account is a Frappe `Website User`, no API key and no `/desk` or `/app` access. This differs from the shared `Hotel Admin` role's Desk flag and is enforced only for `gm@demo.local`.

Verified command shape: UNTESTED on a real site.

Off values are `0`, `"0"`, `False`, `"false"`, `""`, `None`, `"no"` and `"off"` (case-insensitive). Missing or off values render the neutral page with no demo credentials.

Never set `demo_hospitality_enabled` on a site containing real hotel data.

## Login and data

Kamra v2.8.3 already exposes one-tap role login on its own `/login` UI only when the Kamra `kamra_demo_mode` default is on. This app deliberately keeps `/login` owned by `custom_login` and `hospitality_custom`. No demo role buttons are injected into `/login`; role sign-in happens only on `/demo-login`. When a demo user signs out of the app, they return to `/demo-login` (a short-lived `demo_hospitality_session` cookie marks the browser so `/login` redirects to `/demo-login`; the cookie is dropped on the redirect). The marker is set server-side by the `on_login` hook for the six demo accounts, so the redirect does not depend on a cached copy of `demo-login.js`.

The whitelisted `demo_hospitality.api.demo_login` method is guarded by `demo_hospitality_enabled`, accepts only the six fixed role IDs, validates fixed credentials through Frappe `LoginManager`, rate limits requests to 10 per minute per IP and redirects to `/qdynamics-hospitality`. It does not log passwords.

The landing page shows a hero, features, explore grid and CTA band. It has no demo accounts table and no copy buttons. `/demo-login` renders the fixed role quick-login cards for one-tap sign-in. The role table and login tile cards disappear when the flag is off. `/demo-login` returns 302 to `/login` when the flag is off and preserves the query string.

Remove the accounts and disable them with:

```bash
bench --site erpnext.localhost execute demo_hospitality.demo.remove_demo_users
bench --site erpnext.localhost set-config demo_hospitality_enabled 0
```

On an enabled site, after installing and setting the flag, seed Kamra data with:

```bash
bench --site demo.localhost execute kamra.scripts.seed_demo.execute
bench --site demo.localhost execute kamra.scripts.seed_users.execute
```

Verified command shape: UNTESTED on a real site. `seed_demo.execute` is idempotent and seeds its role users when the property already exists. `seed_users.execute` is also idempotent.

## Images

Place optional Quantumberg marks in `demo_hospitality/public/images`.

- `quantumberg-mark.png`: 446 x 461 pixels
- `quantumberg-logo.png`: 1307 x 312 pixels
- `quantumberg-logo-520.png`: 520 x 124 pixels (`/demo-login` at 2x device pixel ratio)

Use these exact PNG or WebP files in `demo_hospitality/public/images/screens`:

- `tape-chart.png`
- `direct-booking.png`
- `reservation-360.png`
- `gst-invoice.png`
- `reports.png`
- `guest-journey.png`
- `restaurant-pos.png`
- `housekeeping-laundry.png`
- `laundry-console.png`
- `self-checkin.png`
- `hero-dashboard.png`

Recommended screenshot size is about 1600 x 1000 pixels, under 400 KB. The landing page detects the files server-side and renders placeholders when absent.

## Tailwind build

Tailwind CLI is installed outside every Frappe app at `/home/vaibhav/tools/tailwind-cli`, pinned to `@tailwindcss/cli@4.3.4`.

Rebuild the two static CSS files:

```bash
cd ~/frappe-v16/frappe-bench/apps/demo_hospitality
bash demo_hospitality/design/scripts/build_css.sh
```

The generated files are `demo_hospitality/public/css/landing.css` and `demo_hospitality/public/css/demo-login.css`. The runtime does not need Node.

## Standalone page mechanism

The landing page at `/` renders its own complete HTML document (`www/demo_hospitality.html`). Frappe serves it standalone because the template source contains `</body>` and no `{% extends %}` tag, so `frappe.website` does not wrap it in `templates/web.html`/`base.html`. There is no Frappe navbar, no "Home / Login" breadcrumb bar, no "Powered by ERPNext" footer, no web container, and no grey box. Header, hero background, CTA band and footer are full-bleed; content is centered in a `max-width: 1280px` container. The separate `/demo-login` page is also standalone.

## Sign-in URL behavior

`/demo-login` uses POST for typed credentials and role buttons. Successful sign-in replaces the browser history entry with the validated target. Invalid targets are replaced or rejected. The page keeps `Cache-Control: no-store` and `Pragma: no-cache`.

## UNTESTED

- `create_demo_users` / `remove_demo_users` executed on a real site (command shape only).
- Kamra `seed_demo.execute` and `seed_users.execute` on a real site.

## Browser test

Run the six-role click test with Playwright against a running server:

```bash
cd ~/frappe-v16/frappe-bench/apps/demo_hospitality
node tests/browser/test_role_clicks.js 8011
```

Replace `8011` with the port of the running bench server.

## Troubleshooting

| Problem | Check |
| --- | --- |
| Before-install stops | Install `payments`, `kamra`, then `hospitality_custom` before `demo_hospitality`. |
| Landing shows no credentials | Set `demo_hospitality_enabled` to a truthy value on only the demo site. |
| Role login fails | Run the Kamra seed and confirm the user exists. |
| `/qdynamics-hospitality` does not open | Confirm `hospitality_custom` is installed and its URL alias is enabled. |
| Logo is missing | Keep exact filenames in `demo_hospitality/public/images`; the text fallback remains visible. |
| Assets or screenshots stale | The `bench` worker on port 8000 may hold stale module code. Restart the bench (`bench start`) and hard-reload the browser so it picks up the current `demo_hospitality` templates and image detector. |
| Assets are stale | Asset URLs include `?v=446461` and `?v=1307312` for cache versioning. |

## Licence and trademarks

Demo Hospitality is MIT licensed.

Kamra PMS is Apache-2.0 licensed. `Kamra`, `Kamra PMS`, `Kamra Agent` and Kamra trademarks remain governed by Kamra's trademark notice. This app uses no Kamra mark and identifies itself as based on Kamra PMS. The "Kamra project" link in the footer points to https://github.com/Kamra-PMS/kamra-pms.

## Button styling

Gradient buttons use a clean `linear-gradient(105deg, #453D89, #C8499A) 0%–100%` fill with no border, matching the reference design at https://edu-demo.quantumberg.com/. Outline buttons keep a solid 1.5px brand border.

## Changelog

### 0.1.0

- Add the Quantumberg demo landing page.
- Add guarded fixed demo-role credentials.
- Add Kamra demo-data install and seed hooks.

### 0.1.1

- Fix gradient buttons: clean full-fill gradient, no border strips (matches reference design).
- Remove demo role button injection from `/login` (web_include hooks removed).
- Add logout redirect: demo users returning to `/login` are redirected to `/demo-login` via a short-lived `demo_hospitality_session` cookie.
- Link "Kamra project" to https://github.com/Kamra-PMS/kamra-pms with `rel="noopener noreferrer"` and `target="_blank"`.
- Add unit tests for the logout redirect hook.

### 0.1.2

- Set the `demo_hospitality_session` marker server-side in the `on_login` hook for the six demo accounts, so sign-out redirect works even when an old cached `demo-login.js` is loaded.
- Clear the marker on a non-demo sign-in (the guest login created during logout is left alone).
- Bump asset versions for `landing.css`, `landing.js`, `demo-login.css` and `demo-login.js` to invalidate long-lived browser caches.
- Landing header and footer logos are links to `/` with the accessible name "Quantumberg Hospitality, back to top"; landing Home links scroll to top, clear the hash and focus the main heading.
- Add a visible focus style for the main heading and jsdom/browser tests for the back-to-top behavior.
- Use `quantumberg-logo-520.png` on `/demo-login` with `width`, `height`, `srcset` and a versioned URL for a cleaner 2x rendering.
- Add unit tests for the server-side marker and browser tests for the logout redirect.
