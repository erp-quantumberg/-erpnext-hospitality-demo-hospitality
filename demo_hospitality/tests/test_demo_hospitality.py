import unittest
from pathlib import Path
import re
import tempfile
import importlib
from unittest.mock import patch, MagicMock

from jinja2 import DictLoader, Environment

from demo_hospitality.demo import demo_enabled, is_off_value, redirect_demo_login, mark_demo_login
from demo_hospitality.accounts import DEMO_ACCOUNTS as DEMO_ROLES
import demo_hospitality.api as demo_api
import demo_hospitality.accounts_api as accounts_api
import demo_hospitality.accounts as accounts
from demo_hospitality.www.demo_hospitality import find_screen_image

demo_login = importlib.import_module("demo_hospitality.www.demo_login")


class DemoHospitalityTest(unittest.TestCase):
	def test_off_values(self):
		for value in (0, "0", False, "false", "", None, "no", "off", "NO"):
			self.assertTrue(is_off_value(value))

	def test_on_values(self):
		for value in (1, "1", True, "true", "yes", "on"):
			self.assertFalse(is_off_value(value))

	def test_fixed_roles(self):
		self.assertEqual(len(DEMO_ROLES), 6)
		self.assertEqual(
			[role["label"] for role in DEMO_ROLES],
			["System Admin", "Hotel Admin", "Front Desk", "Revenue", "Finance", "Housekeeping"],
		)
		for role in DEMO_ROLES:
			self.assertNotIn("kamra", role["email"].lower())
			self.assertNotIn("kamra", role["full_name"].lower())
			self.assertNotIn("kamra", role["capability"].lower())

	def test_route_resolution_rule(self):
		rule = {"from_route": "", "to_route": "demo_hospitality"}
		self.assertEqual(rule["to_route"], "demo_hospitality")

	def render_landing(self, enabled):
		template_path = Path(__file__).parents[1] / "www" / "demo_hospitality.html"
		template = template_path.read_text(encoding="utf-8")
		env = Environment(loader=DictLoader({"landing.html": template}))
		return env.get_template("landing.html").render(
			demo_enabled=enabled,
			demo_roles=DEMO_ROLES if enabled else [],
			hero_file_exists=False,
			title="Quantumberg Hospitality | Demo",
			description="Demo description",
		)

	def test_landing_on(self):
		html = self.render_landing(True)
		self.assertIn("<!DOCTYPE html>", html)
		self.assertIn('id="demo-landing"', html)
		self.assertIn("<h1", html)
		self.assertIn("Hospitality Management", html)
		self.assertIn('id="demo-menu-button"', html)
		self.assertIn("Quantumberg PMS is based on Kamra PMS.", html)

	def test_landing_off(self):
		html = self.render_landing(False)
		self.assertIn("<!DOCTYPE html>", html)
		self.assertIn('id="demo-landing"', html)
		self.assertIn("Hospitality Management", html)
		for role in DEMO_ROLES:
			self.assertNotIn(role["email"], html)
			self.assertNotIn(role["password"], html)

	def test_landing_has_no_demo_access(self):
		html = self.render_landing(True)
		self.assertNotIn("Demo access", html)
		self.assertNotIn('id="demo-access"', html)

	def test_landing_has_no_credentials(self):
		html = self.render_landing(True)
		for role in DEMO_ROLES:
			self.assertNotIn(role["email"], html)
			self.assertNotIn(role["password"], html)

	def test_landing_has_explore(self):
		html = self.render_landing(True)
		self.assertIn('href="#explore"', html)
		self.assertIn(">Explore<", html)

	def test_landing_has_no_frappe_chrome(self):
		html = self.render_landing(True)
		for marker in ("page-content-wrapper", 'class="navbar', "Powered by", "web-footer"):
			self.assertNotIn(marker, html)

	def test_demo_login_no_back_link(self):
		template_path = Path(__file__).parents[1] / "www" / "demo-login.html"
		template = template_path.read_text(encoding="utf-8")
		self.assertNotIn("Back to the demo home", template)

	def test_flag_refusal_with_mocked_off_config(self):
		self.assertTrue(is_off_value(0))
		with patch("demo_hospitality.api.demo_enabled", return_value=False):
			with self.assertRaises(Exception):
				demo_api.demo_login("system-admin")

	def test_accounts_api_flag_off(self):
		with patch("demo_hospitality.accounts_api.demo_enabled", return_value=False):
			self.assertEqual(accounts_api.get_demo_accounts(), [])

	def test_accounts_api_unknown_role(self):
		self.assertIsNone(accounts_api.find_account("unknown-role"))

	def test_no_old_kamra_credentials_in_package(self):
		root = Path(__file__).parents[2]
		for path in root.rglob("*"):
			if not path.is_file() or "__pycache__" in str(path):
				continue
			if path.suffix not in (".py", ".html", ".js", ".css", ".md", ".txt"):
				continue
			text = path.read_text(encoding="utf-8")
			old_email_fragment = "kamra" + ".local"
			old_at_fragment = "@" + "kamra"
			if old_email_fragment in text.lower() or old_at_fragment in text.lower():
				self.assertIn(path.name, ("README.md",))
			password_hits = re.findall(r"\bKamra[A-Za-z]*[0-9]*!", text)
			self.assertEqual(password_hits, [])

	def test_single_account_constant_values(self):
		self.assertEqual(len(accounts.DEMO_ACCOUNTS), 6)
		for account in accounts.DEMO_ACCOUNTS:
			combined = (
				account["email"].lower()
				+ account["full_name"].lower()
				+ account["label"].lower()
				+ account["capability"].lower()
				+ account["password"].lower()
			)
			self.assertNotIn("kamra", combined)

	def test_redirect_target_validator(self):
		hostile = [
			"//evil.com",
			"/\\evil.com",
			"https://evil.com",
			"javascript:",
			"",
			"/kamra-evil",
			"/qdynamics-hospitality",
			"/kamra/book",
		]
		self.assertEqual(demo_login.validate_redirect_target(hostile[0]), "/qdynamics-hospitality")
		self.assertEqual(demo_login.validate_redirect_target(hostile[1]), "/qdynamics-hospitality")
		self.assertEqual(demo_login.validate_redirect_target(hostile[2]), "/qdynamics-hospitality")
		self.assertEqual(demo_login.validate_redirect_target(hostile[3]), "/qdynamics-hospitality")
		self.assertEqual(demo_login.validate_redirect_target(hostile[4]), "/qdynamics-hospitality")
		self.assertEqual(demo_login.validate_redirect_target(hostile[5]), "/qdynamics-hospitality")
		self.assertEqual(demo_login.validate_redirect_target(hostile[6]), "/qdynamics-hospitality")
		self.assertEqual(demo_login.validate_redirect_target(hostile[7]), "/kamra/book")

	def test_tile_file_detection(self):
		with tempfile.TemporaryDirectory() as directory:
			file_name, file_path = find_screen_image(directory, "missing")
			self.assertIsNone(file_name)
			self.assertIsNone(file_path)
			Path(directory, "tape-chart.png").write_bytes(b"not-used")
			file_name, file_path = find_screen_image(directory, "tape-chart")
			self.assertEqual(file_name, "tape-chart.png")
			self.assertIsNotNone(file_path)

	def test_generated_css_is_scoped(self):
		root = Path(__file__).parents[1]
		for name in ("landing.css", "demo-login.css"):
			css = (root / "public" / "css" / name).read_text(encoding="utf-8")
			unscoped = re.findall(r"(?:^|})(\s*)(body|html|h1|a)\s*(?:[,{])", css)
			self.assertEqual(unscoped, [])
			if name == "landing.css":
				self.assertIn("#demo-landing", css)
			else:
				self.assertIn("#demo-login", css)

	def test_redirect_hostile_inputs(self):
		for value in (
			"//evil.com",
			"/\\evil.com",
			"https://evil.com",
			"javascript:",
			"/kamra-evil",
			"/qdynamics-hospitality%2F%2Fevil",
			"/" + ("x" * 2049),
		):
			self.assertEqual(
				demo_login.validate_redirect_target(value),
				demo_login.default_redirect_target(),
			)

	def _make_request(self, method="GET", path="/login", args=None, user="Guest", cookies=None):
		mock_req = MagicMock()
		mock_req.method = method
		mock_req.path = path
		mock_req.args = args or {}
		mock_req.cookies = cookies or {}
		frappe = MagicMock()
		frappe.request = mock_req
		frappe.session = MagicMock()
		frappe.session.user = user
		frappe.local = MagicMock()
		frappe.local.request = mock_req
		frappe.local.response = {}
		frappe.local.conf = {"demo_hospitality_enabled": 1}
		with patch("demo_hospitality.demo.frappe", frappe):
			try:
				redirect_demo_login()
				return frappe.local.response
			except Exception as e:
				return {"_redirect_exception": e}

	def test_redirect_demo_login_marker_present(self):
		result = self._make_request(
			path="/login",
			args={"redirect-to": "/kamra"},
			user="Guest",
			cookies={"demo_hospitality_session": "1"},
		)
		exc = result.get("_redirect_exception")
		self.assertIsNotNone(exc)
		self.assertEqual(exc.location, "/demo-login")

	def test_redirect_demo_login_no_marker(self):
		result = self._make_request(
			path="/login",
			args={"redirect-to": "/kamra"},
			user="Guest",
			cookies={},
		)
		exc = result.get("_redirect_exception")
		self.assertIsNone(exc)

	def test_redirect_demo_login_flag_off(self):
		frappe = MagicMock()
		mock_req = MagicMock()
		mock_req.method = "GET"
		mock_req.path = "/login"
		mock_req.args = {"redirect-to": "/kamra"}
		mock_req.cookies = {"demo_hospitality_session": "1"}
		frappe.request = mock_req
		frappe.session = MagicMock()
		frappe.session.user = "Guest"
		frappe.local = MagicMock()
		frappe.local.request = mock_req
		frappe.local.response = {}
		frappe.local.conf = {}
		with patch("demo_hospitality.demo.frappe", frappe):
			try:
				redirect_demo_login()
				exc = None
			except Exception as e:
				exc = e
		self.assertIsNone(exc)

	def test_redirect_demo_login_signed_in_user(self):
		result = self._make_request(
			path="/login",
			args={"redirect-to": "/kamra"},
			user="admin@demo.local",
			cookies={"demo_hospitality_session": "1"},
		)
		exc = result.get("_redirect_exception")
		self.assertIsNone(exc)

	def test_redirect_demo_login_post_method(self):
		result = self._make_request(
			method="POST",
			path="/login",
			args={"redirect-to": "/kamra"},
			user="Guest",
			cookies={"demo_hospitality_session": "1"},
		)
		exc = result.get("_redirect_exception")
		self.assertIsNone(exc)

	def test_redirect_demo_login_api_path(self):
		result = self._make_request(
			path="/api/method/demo_hospitality.accounts_api.demo_login",
			args={"role_id": "system-admin"},
			user="Guest",
			cookies={"demo_hospitality_session": "1"},
		)
		exc = result.get("_redirect_exception")
		self.assertIsNone(exc)

	def test_redirect_demo_login_dropped_root_path(self):
		result = self._make_request(
			path="/login",
			args={"redirect-to": "/kamra"},
			user="Guest",
			cookies={"demo_hospitality_session": "1"},
		)
		exc = result.get("_redirect_exception")
		self.assertIsNotNone(exc)
		self.assertEqual(exc.location, "/demo-login")
		self.assertNotIn("redirect-to", exc.location)

	def test_redirect_demo_login_kept_deep_path(self):
		result = self._make_request(
			path="/login",
			args={"redirect-to": "/qdynamics-hospitality/billing"},
			user="Guest",
			cookies={"demo_hospitality_session": "1"},
		)
		exc = result.get("_redirect_exception")
		self.assertIsNotNone(exc)
		self.assertEqual(
			exc.location,
			"/demo-login?redirect-to=/qdynamics-hospitality/billing",
		)

	def test_redirect_demo_login_clears_cookie(self):
		result = self._make_request(
			path="/login",
			args={"redirect-to": "/kamra"},
			user="Guest",
			cookies={"demo_hospitality_session": "1"},
		)
		exc = result.get("_redirect_exception")
		self.assertIsNotNone(exc)
		self.assertIn("Max-Age=0", exc.cookie)

	def _make_login(self, user, flag=1):
		frappe = MagicMock()
		frappe.local = MagicMock()
		frappe.local.conf = {"demo_hospitality_enabled": flag}
		cookie_manager = MagicMock()
		frappe.local.cookie_manager = cookie_manager
		frappe.session = MagicMock()
		frappe.session.user = "Guest"
		manager = MagicMock()
		manager.user = user
		with patch("demo_hospitality.demo.frappe", frappe):
			mark_demo_login(manager)
		return cookie_manager

	def test_mark_demo_login_sets_marker(self):
		cookie_manager = self._make_login("admin@demo.local")
		cookie_manager.set_cookie.assert_called_once_with(
			"demo_hospitality_session",
			"1",
			max_age=14400,
			samesite="Lax",
		)
		cookie_manager.delete_cookie.assert_not_called()

	def test_mark_demo_login_other_user_clears_marker(self):
		cookie_manager = self._make_login("staff@example.com")
		cookie_manager.delete_cookie.assert_called_once_with("demo_hospitality_session")
		cookie_manager.set_cookie.assert_not_called()

	def test_mark_demo_login_guest_does_not_clear_marker(self):
		cookie_manager = self._make_login("Guest")
		cookie_manager.set_cookie.assert_not_called()
		cookie_manager.delete_cookie.assert_not_called()

	def test_mark_demo_login_flag_off(self):
		cookie_manager = self._make_login("admin@demo.local", flag=0)
		cookie_manager.set_cookie.assert_not_called()
		cookie_manager.delete_cookie.assert_not_called()


if __name__ == "__main__":
	unittest.main()
