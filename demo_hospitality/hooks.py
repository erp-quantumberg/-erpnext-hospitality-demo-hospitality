app_name = "demo_hospitality"
app_title = "Demo Hospitality"
app_publisher = "Vaibhav Hirgond"
app_description = "Quantumberg demo landing page and demo login for the Kamra-based hospitality platform"
app_email = "vaibhavhirgond2004@gmail.com"
app_license = "mit"

# Apps
# ------------------

required_apps = ["kamra", "hospitality_custom"]
before_install = "demo_hospitality.install.before_install"
after_install = "demo_hospitality.install.after_install"
home_page = "demo_hospitality"
website_route_rules = [
	{"from_route": "/", "to_route": "demo_hospitality"},
	{"from_route": "/demo-login", "to_route": "demo-login"},
]
# web_include_css = "/assets/demo_hospitality/css/login-demo.css"
# web_include_js = "/assets/demo_hospitality/js/login-demo.js"
before_request = ["demo_hospitality.demo.block_hotel_admin_desk", "demo_hospitality.demo.redirect_demo_login"]
on_login = ["demo_hospitality.demo.mark_demo_login"]

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "demo_hospitality",
# 		"logo": "/assets/demo_hospitality/logo.png",
# 		"title": "Demo Hospitality",
# 		"route": "/demo_hospitality",
# 		"has_permission": "demo_hospitality.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/demo_hospitality/css/demo_hospitality.css"
# app_include_js = "/assets/demo_hospitality/js/demo_hospitality.js"

# include js, css files in header of web template
# web_include_css = "/assets/demo_hospitality/css/demo_hospitality.css"
# web_include_js = "/assets/demo_hospitality/js/demo_hospitality.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "demo_hospitality/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "demo_hospitality/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "demo_hospitality.utils.jinja_methods",
# 	"filters": "demo_hospitality.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "demo_hospitality.install.before_install"
# after_install = "demo_hospitality.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "demo_hospitality.uninstall.before_uninstall"
# after_uninstall = "demo_hospitality.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "demo_hospitality.utils.before_app_install"
# after_app_install = "demo_hospitality.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "demo_hospitality.utils.before_app_uninstall"
# after_app_uninstall = "demo_hospitality.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "demo_hospitality.build.after_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "demo_hospitality.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"demo_hospitality.tasks.all"
# 	],
# 	"daily": [
# 		"demo_hospitality.tasks.daily"
# 	],
# 	"hourly": [
# 		"demo_hospitality.tasks.hourly"
# 	],
# 	"weekly": [
# 		"demo_hospitality.tasks.weekly"
# 	],
# 	"monthly": [
# 		"demo_hospitality.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "demo_hospitality.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "demo_hospitality.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "demo_hospitality.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "demo_hospitality.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["demo_hospitality.utils.before_request"]
# after_request = ["demo_hospitality.utils.after_request"]

# Job Events
# ----------
# before_job = ["demo_hospitality.utils.before_job"]
# after_job = ["demo_hospitality.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"demo_hospitality.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []

