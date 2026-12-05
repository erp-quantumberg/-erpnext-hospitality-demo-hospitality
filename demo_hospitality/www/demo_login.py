from urllib.parse import unquote

import frappe
from frappe.sessions import get_csrf_token

from demo_hospitality.accounts import DEMO_ACCOUNTS
from demo_hospitality.accounts_api import demo_enabled
from demo_hospitality.frontend_assets import boot_json, frontend_asset_version
from hospitality_custom.desk_integration import alias_disabled


MAX_REDIRECT_LENGTH = 2048


def validate_redirect_target(value):
	if not value or not isinstance(value, str):
		return default_redirect_target()
	if len(value) > MAX_REDIRECT_LENGTH:
		return default_redirect_target()
	if "%2f" in value.lower() or "%5c" in value.lower():
		return default_redirect_target()
	if not value.startswith("/") or value.startswith("//"):
		return default_redirect_target()
	if "\\" in value:
		return default_redirect_target()
	try:
		decoded = unquote(value)
	except Exception:
		return default_redirect_target()
	if "\\" in decoded or decoded.startswith("//"):
		return default_redirect_target()
	lower = decoded.lower()
	if lower.startswith("https:") or lower.startswith("http:") or lower.startswith("javascript:"):
		return default_redirect_target()
	if not (decoded == "/qdynamics-hospitality" or decoded.startswith("/qdynamics-hospitality/") or decoded == "/kamra" or decoded.startswith("/kamra/")):
		return default_redirect_target()
	return value


def default_redirect_target():
	if alias_disabled():
		return "/kamra"
	return "/qdynamics-hospitality"


def account_options():
	return [
		{"role_id": account["role_id"], "label": account["label"]}
		for account in DEMO_ACCOUNTS
	]


def get_context(context):
	context.no_cache = 1
	if hasattr(frappe.local, "response_headers"):
		frappe.local.response_headers.set("Cache-Control", "no-store")
		frappe.local.response_headers.set("Pragma", "no-cache")

	target = validate_redirect_target(
		frappe.form_dict.get("redirect-to")
		or frappe.form_dict.get("redirect_to")
	)

	if frappe.session.user != "Guest":
		frappe.local.flags.redirect_location = target
		raise frappe.Redirect(302)

	if not demo_enabled():
		query_string = frappe.request.query_string.decode("utf-8") if frappe.request else ""
		location = "/login"
		if query_string:
			location = location + "?" + query_string
		frappe.local.flags.redirect_location = location
		raise frappe.Redirect(302)

	accounts = account_options()
	boot = {
		"demo_enabled": True,
		"csrf_token": get_csrf_token(),
		"redirect_target": target,
		"demo_accounts": accounts,
	}
	context.demo_enabled = True
	context.demo_accounts = accounts
	context.redirect_target = target
	context.boot = boot
	context.boot_json = boot_json(boot)
	context.login_css_version = frontend_asset_version("demo-login.css")
	context.login_js_version = frontend_asset_version("demo-login.js")
	return context
