import frappe

from demo_hospitality import accounts_api
from demo_hospitality.accounts import DEMO_ACCOUNTS
from demo_hospitality.demo import demo_enabled


@frappe.whitelist(allow_guest=True)
def get_demo_roles():
	if not demo_enabled():
		return []
	roles = []
	for role in DEMO_ACCOUNTS:
		roles.append({
			"role_id": role["role_id"],
			"label": role["label"],
			"capability": role["capability"],
		})
	return roles


@frappe.whitelist(allow_guest=True)
def demo_login(role_id):
	return accounts_api.demo_login(role_id)
