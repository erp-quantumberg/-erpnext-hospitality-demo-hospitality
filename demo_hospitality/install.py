import frappe


def before_install():
	try:
		frappe.get_app_path("kamra")
		frappe.get_app_path("hospitality_custom")
	except Exception:
		frappe.throw(
			"Demo Hospitality requires kamra and hospitality_custom to be installed first.",
			title="Missing required app",
		)


def after_install():
	from demo_hospitality.demo import demo_enabled

	if not demo_enabled():
		return
	from demo_hospitality.demo import create_demo_users
	create_demo_users()
