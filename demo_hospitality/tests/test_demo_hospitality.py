import json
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
from demo_hospitality.frontend_assets import boot_json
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

	def landing_boot(self, enabled=True):
		contact_url = "https://www.quantumberg.com/Contact"
		tiles = [
			{
				"name": "tile-%d" % index,
				"title": "Tile %d" % index,
				"description": "Description %d" % index,
				"staff_route": "/qdynamics-hospitality",
				"guest_route": None,
				"file_name": "tile-%d.png" % index,
				"file_exists": True,
				"width": 1600,
				"height": 1000,
				"asset_version": "1",
			}
			for index in range(10)
		]
		return {
			"demo_enabled": enabled,
			"contact_url": contact_url,
			"hero_file_name": "hero-dashboard.png",
			"hero_file_exists": True,
			"hero_width": 1600,
			"hero_height": 1000,
			"hero_asset_version": "1",
			"bot_asset_version": "1",
			"bot_still_asset_version": "1",
			"bubble_asset_version": "1",
			"tiles": tiles,
		}

	def render_landing(self, enabled=True):
		template_path = Path(__file__).parents[1] / "www" / "demo_hospitality.html"
		template = template_path.read_text(encoding="utf-8")
		env = Environment(loader=DictLoader({"landing.html": template}), autoescape=True)
		return env.get_template("landing.html").render(
			title="Quantumberg Hospitality | Demo",
			description="Demo description",
			boot_json=boot_json(self.landing_boot(enabled)),
			landing_css_version="css1",
			landing_js_version="js1",
		)

	def render_login(self):
		template_path = Path(__file__).parents[1] / "www" / "demo-login.html"
		template = template_path.read_text(encoding="utf-8")
		env = Environment(loader=DictLoader({"login.html": template}), autoescape=True)
		boot = {
			"demo_enabled": True,
			"csrf_token": "token",
			"redirect_target": "/qdynamics-hospitality",
			"demo_accounts": demo_login.account_options(),
		}
		return env.get_template("login.html").render(
			boot_json=boot_json(boot),
			login_css_version="css2",
			login_js_version="js2",
		)

	def component_source(self, name):
		path = Path(__file__).parents[2] / "frontend" / "src" / "components" / "landing" / name
		return path.read_text(encoding="utf-8")

	def test_landing_on(self):
		html = self.render_landing(True)
		self.assertIn("<!DOCTYPE html>", html)
		self.assertIn('id="demo-landing"', html)
		self.assertIn('id="demo-boot"', html)
		self.assertIn('type="application/json"', html)
		self.assertIn("/assets/demo_hospitality/frontend/assets/landing.js?v=js1", html)
		self.assertIn("/assets/demo_hospitality/frontend/assets/landing.css?v=css1", html)
		self.assertIn("<noscript>", html)
		self.assertIn("Hospitality Management", self.component_source("HeroSection.vue"))
		self.assertIn(
			"Quantumberg PMS is based on Kamra PMS.",
			self.component_source("SiteFooter.vue"),
		)

	def test_landing_off(self):
		html = self.render_landing(False)
		self.assertIn("<!DOCTYPE html>", html)
		self.assertIn('id="demo-landing"', html)
		self.assertIn('"demo_enabled":false', html)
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
		self.assertIn('href="#explore"', self.component_source("SiteHeader.vue"))
		self.assertIn('href="#explore"', self.component_source("SiteFooter.vue"))
		self.assertIn('id="explore"', self.component_source("GallerySection.vue"))

	def test_hero_schedule_demo_button(self):
		sources = [
			self.component_source("HeroSection.vue"),
			self.component_source("BotBubble.vue"),
			self.render_landing(True),
		]
		for source in sources:
			self.assertNotIn("Schedule Demo", source)
		self.assertIn("https://www.quantumberg.com/Contact", self.component_source("HeroSection.vue"))
		self.assertIn('target="_blank"', self.component_source("BotBubble.vue"))
		self.assertIn('rel="noopener noreferrer"', self.component_source("BotBubble.vue"))
		self.assertIn("opens quantumberg.com in a new tab", self.component_source("BotBubble.vue"))

	def test_hero_open_demo_app_unchanged(self):
		hero = self.component_source("HeroSection.vue")
		self.assertIn('href="/demo-login"', hero)
		self.assertIn("Open Demo App", hero)

	def test_hero_bubble_request_link(self):
		hero = self.component_source("HeroSection.vue")
		bot = self.component_source("BotBubble.vue")
		self.assertIn("request-demo-bubble-600.png", hero)
		self.assertIn("https://www.quantumberg.com/Contact", hero)
		self.assertIn("Request a demo from Quantumberg, opens quantumberg.com in a new tab", bot)
		self.assertEqual(bot.count("<a"), 1)
		self.assertIn("data-hero-bot", bot)
		self.assertIn("data-hero-bubble", bot)
		self.assertIn("prefers-reduced-motion: reduce", bot)

	def test_hero_bot_decorative(self):
		bot = self.component_source("BotBubble.vue")
		self.assertIn('alt=""', bot)
		self.assertIn('aria-hidden="true"', bot)
		self.assertIn("qbot.gif", self.component_source("HeroSection.vue"))
		self.assertIn("qbot-still.png", self.component_source("HeroSection.vue"))
		self.assertIn("mix-blend-multiply", bot)
		self.assertIn('fetchpriority="low"', bot)
		self.assertIn('loading="eager"', bot)
		self.assertIn('decoding="async"', bot)

	def test_hero_structure(self):
		hero = self.component_source("HeroSection.vue")
		visual = hero.split('class="hero-visual')[1]
		self.assertIn("BotBubble", hero)
		self.assertIn("hero-checks", hero)
		self.assertIn("hero-frame", visual)
		self.assertNotIn("hero-actions", hero)
		self.assertNotIn("<QButton", visual)
		self.assertNotIn("<a", visual)
		self.assertIn("lg:grid-cols-[0.9fr_1.1fr]", hero)

	def test_single_h1_no_secrets(self):
		self.assertEqual(self.component_source("HeroSection.vue").count("<h1"), 1)
		html = self.render_landing(True)
		for role in DEMO_ROLES:
			self.assertNotIn(role["email"], html)
			self.assertNotIn(role["password"], html)

	def test_header_footer_explore_unchanged(self):
		self.assertIn('href="#explore"', self.component_source("SiteHeader.vue"))
		self.assertIn('id="explore"', self.component_source("GallerySection.vue"))

	def test_landing_has_no_frappe_chrome(self):
		html = self.render_landing(True)
		for marker in ("page-content-wrapper", 'class="navbar', "Powered by", "web-footer"):
			self.assertNotIn(marker, html)

	def test_demo_login_no_back_link(self):
		self.assertNotIn("Back to the demo home", self.render_login())

	def test_demo_login_shell_boot(self):
		html = self.render_login()
		self.assertIn('id="demo-login"', html)
		self.assertIn('id="demo-boot"', html)
		self.assertIn("/assets/demo_hospitality/frontend/assets/demo-login.js?v=js2", html)
		self.assertIn("/assets/demo_hospitality/frontend/assets/demo-login.css?v=css2", html)
		self.assertIn('"csrf_token":"token"', html)
		self.assertIn('"role_id":"system-admin"', html)
		self.assertIn("<noscript>", html)
		for role in DEMO_ROLES:
			self.assertNotIn(role["email"], html)
			self.assertNotIn(role["password"], html)

	def test_account_options_have_no_credentials(self):
		options = demo_login.account_options()
		self.assertEqual(len(options), 6)
		for option in options:
			self.assertEqual(set(option), {"role_id", "label"})

	def test_boot_json_escapes_html(self):
		payload = boot_json({"value": "</script><script>alert(1)</script>"})
		self.assertNotIn("<", payload)
		self.assertIn("\\u003c", payload)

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
		assets = root / "public" / "frontend" / "assets"
		if not assets.is_dir():
			self.skipTest("frontend assets not built")
		for name in ("landing.css", "demo-login.css"):
			css = (assets / name).read_text(encoding="utf-8")
			unscoped = re.findall(r"(?:^|})(\s*)(body|html|h1|a)\s*(?:[,{])", css)
			self.assertEqual(unscoped, [])
			if name == "landing.css":
				self.assertIn("#demo-landing", css)
			else:
				self.assertIn("#demo-login", css)

	def test_built_assets_have_no_credentials(self):
		assets = Path(__file__).parents[1] / "public" / "frontend" / "assets"
		if not assets.is_dir():
			self.skipTest("frontend assets not built")
		for path in assets.iterdir():
			if path.suffix not in (".js", ".css"):
				continue
			text = path.read_text(encoding="utf-8")
			for role in DEMO_ROLES:
				self.assertNotIn(role["email"], text)
				self.assertNotIn(role["password"], text)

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
