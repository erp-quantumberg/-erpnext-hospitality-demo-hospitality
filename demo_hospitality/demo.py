import frappe
from werkzeug.utils import redirect
from werkzeug.exceptions import HTTPException
from demo_hospitality.accounts import DEMO_ACCOUNTS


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


def find_demo_role(role_id):
	for role in DEMO_ACCOUNTS:
		if role["role_id"] == role_id:
			return role
	return None


def get_property_name():
	property_name = "Quantumberg Demo Palace"
	if frappe.db.exists("Property", property_name):
		return property_name
	properties = frappe.get_all("Property", fields=["name"], limit_page_length=1)
	if properties:
		return properties[0].name
	frappe.throw("The demo property is not available.")


def create_demo_users():
	if not demo_enabled():
		frappe.throw("Demo users require demo_hospitality_enabled.")

	from frappe.utils.password import update_password

	property_name = get_property_name()
	created = []
	updated = []

	for spec in DEMO_ACCOUNTS:
		if frappe.db.exists("User", spec["email"]):
			user = frappe.get_doc("User", spec["email"])
			action = "updated"
		else:
			user = frappe.get_doc({
				"doctype": "User",
				"email": spec["email"],
				"first_name": spec["full_name"],
				"enabled": 1,
				"user_type": "System User",
				"send_welcome_email": 0,
			})
			action = "created"

		user.enabled = 1
		if spec["role_id"] == "hotel-admin":
			user.user_type = "Website User"
		else:
			user.user_type = "System User"
		user.send_welcome_email = 0
		user.first_name = spec["full_name"]
		user.set("roles", [])
		for role_name in spec["roles"]:
			user.append("roles", {"role": role_name})
		if spec["role_id"] == "hotel-admin":
			user.api_key = ""
		if action == "created":
			user.insert(ignore_permissions=True)
		else:
			user.save(ignore_permissions=True)
		if spec["role_id"] == "hotel-admin":
			frappe.db.set_value("User", spec["email"], "user_type", "Website User")
		update_password(user.name, spec["password"], logout_all_sessions=False)

		if not frappe.db.exists("User Permission", {
			"user": spec["email"],
			"allow": "Property",
			"for_value": property_name,
		}):
			frappe.get_doc({
				"doctype": "User Permission",
				"user": spec["email"],
				"allow": "Property",
				"for_value": property_name,
				"apply_to_all_doctypes": 1,
			}).insert(ignore_permissions=True)

		if action == "created":
			created.append(spec["email"])
		else:
			updated.append(spec["email"])

	frappe.db.commit()
	return {"created": created, "updated": updated, "property": property_name}


def remove_demo_users():
	if not demo_enabled():
		frappe.throw("Removing demo users requires demo_hospitality_enabled.")

	disabled = []
	for spec in DEMO_ACCOUNTS:
		if not frappe.db.exists("User", spec["email"]):
			continue
		user = frappe.get_doc("User", spec["email"])
		user.enabled = 0
		user.save(ignore_permissions=True)
		frappe.db.delete("User Permission", {"user": spec["email"], "allow": "Property"})
		disabled.append(spec["email"])

	frappe.db.commit()
	return {"disabled": disabled}


def block_hotel_admin_desk():
	if frappe.session.user != "gm@demo.local":
		return
	path = frappe.request.path if frappe.request else ""
	if path == "/desk" or path == "/app" or path.startswith("/app/"):
		frappe.throw("Desk access is not enabled for this demo role.", frappe.PermissionError)


DEMO_SESSION_COOKIE = "demo_hospitality_session"
DEMO_SESSION_MAX_AGE = 14400
DEMO_LOGOUT_PENDING_CACHE = "demo_hospitality_logout_pending"
DEMO_LOGOUT_PENDING_SECONDS = 5


class _DemoRedirect(HTTPException):
	code = 302

	def __init__(self, location, cookie=None):
		self.location = location
		self.cookie = cookie
		super().__init__()

	def get_response(self, environ=None, scope=None):
		resp = redirect(self.location, code=self.code)
		if self.cookie:
			resp.headers["Set-Cookie"] = self.cookie
		return resp


def _is_off_value(value):
	if value is None:
		return True
	if isinstance(value, (int, float)):
		return value in (0, 0.0)
	if isinstance(value, str):
		return value.strip().lower() in ("0", "false", "", "no", "off")
	if isinstance(value, bool):
		return not value
	return False


def _demo_enabled():
	conf = getattr(frappe.local, "conf", None)
	if conf is None:
		return False
	if "demo_hospitality_enabled" not in conf:
		return False
	return not _is_off_value(conf.get("demo_hospitality_enabled"))


def _demo_login_paths():
	return ("/login", "/kamra/login", "/qdynamics-hospitality/login")


def _deep_display_path(path):
	if path == "/qdynamics-hospitality" or path == "/kamra":
		return None
	if path.startswith("/qdynamics-hospitality/"):
		return path
	return None


def _demo_logout_pending():
	cache = getattr(frappe, "cache", None)
	if cache is None:
		return False
	pending = cache.get_value(DEMO_LOGOUT_PENDING_CACHE, expires=True, use_local_cache=False)
	return pending is True


def _is_login_duplicate(request):
	headers = getattr(request, "headers", None)
	if headers is None:
		return False
	referer = headers.get("Referer", "")
	if not isinstance(referer, str):
		return False
	referer = referer.split("?", 1)[0].rstrip("/")
	return referer.endswith("/login")


def redirect_demo_login():
	if frappe.request.method != "GET":
		return
	path = frappe.request.path if frappe.request else ""
	if path not in _demo_login_paths():
		return
	if not _demo_enabled():
		return
	if frappe.session.user != "Guest":
		return
	cookies = frappe.request.cookies if frappe.request else {}
	has_marker = cookies.get(DEMO_SESSION_COOKIE) == "1"
	pending = _demo_logout_pending()
	duplicate = pending and _is_login_duplicate(frappe.request)
	if not has_marker and not duplicate:
		return

	cache = getattr(frappe, "cache", None)
	if cache is not None:
		if has_marker:
			cache.set_value(
				DEMO_LOGOUT_PENDING_CACHE,
				True,
				expires_in_sec=DEMO_LOGOUT_PENDING_SECONDS,
			)
		else:
			cache.delete_value(DEMO_LOGOUT_PENDING_CACHE)

	redirect_to = frappe.request.args.get("redirect-to") if frappe.request else ""
	kept = _deep_display_path(redirect_to) if redirect_to else None
	target = "/demo-login"
	if kept:
		target = "/demo-login?redirect-to=" + kept

	raise _DemoRedirect(
		target,
		cookie=DEMO_SESSION_COOKIE + "=; Path=/; Max-Age=0; SameSite=Lax",
	)


def mark_demo_login(login_manager=None):
	if not _demo_enabled():
		return
	user = getattr(login_manager, "user", None) or frappe.session.user
	cookie_manager = getattr(frappe.local, "cookie_manager", None)
	if cookie_manager is None:
		return
	for spec in DEMO_ACCOUNTS:
		if spec["email"] == user:
			cookie_manager.set_cookie(
				DEMO_SESSION_COOKIE,
				"1",
				max_age=DEMO_SESSION_MAX_AGE,
				samesite="Lax",
			)
			return
	if user and user != "Guest":
		cookie_manager.delete_cookie(DEMO_SESSION_COOKIE)


def inspect_landing_screens():
	import os
	from demo_hospitality.www.demo_hospitality import find_screen_image, png_size
	base_path = os.path.abspath(
		os.path.join(
			os.path.dirname(__file__),
			"public",
			"images",
			"screens",
		)
	)
	names = [
		"hero-dashboard",
		"tape-chart",
		"direct-booking",
		"reservation-360",
		"gst-invoice",
		"reports",
		"guest-journey",
		"restaurant-pos",
		"housekeeping-laundry",
		"laundry-console",
		"self-checkin",
	]
	result = []
	for name in names:
		file_name, file_path = find_screen_image(base_path, name)
		if file_path:
			width, height = png_size(file_path)
			result.append({
				"name": name,
				"found": True,
				"file": file_name,
				"width": width,
				"height": height,
			})
		else:
			result.append({"name": name, "found": False})
	return result
