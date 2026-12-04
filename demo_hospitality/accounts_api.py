import frappe
from frappe.auth import LoginManager
from frappe.rate_limiter import rate_limit
import importlib


def fresh_accounts():
	module = importlib.import_module("demo_hospitality.accounts")
	module = importlib.reload(module)
	return module.DEMO_ACCOUNTS


def is_off_value(value):
	if value is None:
		return True
	if isinstance(value, (int, float)):
		return value in (0, 0.0)
	if isinstance(value, str):
		return value.strip().lower() in ("0", "false", "", "no", "off")
	if isinstance(value, bool):
		return not value
	return False


def demo_enabled():
	conf = getattr(frappe.local, "conf", None)
	if conf is None:
		return False
	if "demo_hospitality_enabled" not in conf:
		return False
	return not is_off_value(conf.get("demo_hospitality_enabled"))


def find_account(role_id):
	for account in fresh_accounts():
		if account["role_id"] == role_id:
			return account
	return None


@frappe.whitelist(allow_guest=True)
def get_demo_accounts():
	if not demo_enabled():
		return []
	accounts = []
	for account in fresh_accounts():
		accounts.append({
			"role_id": account["role_id"],
			"label": account["label"],
			"email": account["email"],
			"password": account["password"],
			"capability": account["capability"],
		})
	return accounts


@frappe.whitelist(allow_guest=True)
@rate_limit(limit=10, seconds=60)
def demo_login(role_id):
	if not demo_enabled():
		frappe.throw("Demo login is not enabled for this site.", frappe.PermissionError)
	account = find_account(role_id)
	if account is None:
		frappe.throw("Unknown demo role.", frappe.PermissionError)
	if not frappe.db.exists("User", account["email"]):
		frappe.throw("This demo role is not seeded yet.", frappe.ValidationError)

	manager = LoginManager()
	manager.login_as(account["email"])
	frappe.db.commit()

	redirect_to = "/qdynamics-hospitality"
	from hospitality_custom.desk_integration import alias_disabled
	if alias_disabled():
		redirect_to = "/kamra"
	return {"redirect_to": redirect_to}
