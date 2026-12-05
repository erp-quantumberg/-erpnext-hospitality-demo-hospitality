import os
import struct
from functools import lru_cache

import frappe

from demo_hospitality.accounts_api import demo_enabled
from demo_hospitality.frontend_assets import boot_json, frontend_asset_version


FALLBACK_SIZE = (1600, 1000)


def _png_size(header):
	if len(header) >= 24 and header[:8] == b"\x89PNG\r\n\x1a\n":
		return struct.unpack(">II", header[16:24])
	return None


def _webp_size(data):
	if len(data) < 16 or data[:4] != b"RIFF" or data[8:12] != b"WEBP":
		return None
	chunk = data[12:16]
	if chunk == b"VP8X" and len(data) >= 30:
		width = int.from_bytes(data[24:27], "little") + 1
		height = int.from_bytes(data[27:30], "little") + 1
		return (width, height)
	if chunk == b"VP8L" and len(data) >= 25:
		bits = int.from_bytes(data[21:25], "little")
		width = (bits & 0x3FFF) + 1
		height = ((bits >> 14) & 0x3FFF) + 1
		return (width, height)
	if chunk == b"VP8 " and len(data) >= 30:
		width = int.from_bytes(data[26:28], "little") & 0x3FFF
		height = int.from_bytes(data[28:30], "little") & 0x3FFF
		return (width, height)
	return None


@lru_cache(maxsize=256)
def _cached_image_size(path, modified):
	try:
		with open(path, "rb") as image_file:
			data = image_file.read(64)
	except OSError:
		return FALLBACK_SIZE
	size = _png_size(data)
	if size is None:
		size = _webp_size(data)
	if size is None or not size[0] or not size[1]:
		return FALLBACK_SIZE
	return size


def image_size(path):
	try:
		modified = int(os.path.getmtime(path))
	except OSError:
		return FALLBACK_SIZE
	return _cached_image_size(path, modified)


def png_size(path):
	return image_size(path)


def find_screen_image(base_path, name):
	for extension in ("png", "webp"):
		path = os.path.join(base_path, name + "." + extension)
		if os.path.isfile(path):
			return name + "." + extension, path
	try:
		entries = os.listdir(base_path)
	except OSError:
		return None, None
	lookup = {}
	for entry in entries:
		lookup[entry.lower()] = entry
	for extension in ("png", "webp"):
		entry = lookup.get((name + "." + extension).lower())
		if entry:
			path = os.path.join(base_path, entry)
			if os.path.isfile(path):
				return entry, path
	return None, None


CONTACT_URL = "https://www.quantumberg.com/Contact"
IMAGES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "public", "images"))


def _asset_version(name, folder):
	path = os.path.join(folder, name)
	if not os.path.isfile(path):
		return "0"
	try:
		return str(int(os.path.getmtime(path)))
	except OSError:
		return "0"


def get_context(context):
	enabled = demo_enabled()
	context.no_cache = 1
	context.demo_enabled = enabled
	context.title = "Quantumberg Hospitality | Demo"
	context.description = "Explore a live Quantumberg hospitality sample hotel: reservations, folios, GST billing, housekeeping, restaurant POS and revenue reporting."
	screens_path = os.path.abspath(
		os.path.join(os.path.dirname(__file__), "..", "public", "images", "screens")
	)
	hero_file_name, hero_file_path = find_screen_image(screens_path, "hero-dashboard")
	context.hero_file_name = hero_file_name
	context.hero_file_exists = hero_file_path is not None
	context.hero_width = FALLBACK_SIZE[0]
	context.hero_height = FALLBACK_SIZE[1]
	context.hero_asset_version = "0"
	context.contact_url = CONTACT_URL
	context.bot_asset_version = _asset_version("qbot.gif", IMAGES_DIR)
	context.bot_still_asset_version = _asset_version("qbot-still.png", IMAGES_DIR)
	context.bubble_asset_version = _asset_version("request-demo-bubble-600.png", IMAGES_DIR)
	if hero_file_path:
		context.hero_width, context.hero_height = image_size(hero_file_path)
		context.hero_asset_version = str(int(os.path.getmtime(hero_file_path)))
	tiles = [
		{"name": "tape-chart", "title": "Tape chart", "description": "Plan room availability and property movement.", "staff_route": "/qdynamics-hospitality/calendar", "guest_route": None},
		{"name": "direct-booking", "title": "Direct booking", "description": "Explore the direct reservation journey.", "staff_route": None, "guest_route": "/kamra/book"},
		{"name": "reservation-360", "title": "Reservation 360", "description": "View reservation details and the guest stay.", "staff_route": "/qdynamics-hospitality/reservations", "guest_route": None},
		{"name": "gst-invoice", "title": "GST invoice", "description": "Review folios and tax-ready billing.", "staff_route": "/qdynamics-hospitality/billing", "guest_route": None},
		{"name": "reports", "title": "Reports", "description": "Inspect operational and revenue reporting.", "staff_route": "/qdynamics-hospitality/reports", "guest_route": None},
		{"name": "guest-journey", "title": "Guest journey", "description": "Follow guests from booking through stay.", "staff_route": "/qdynamics-hospitality/guests", "guest_route": None},
		{"name": "restaurant-pos", "title": "Restaurant POS", "description": "Handle outlets, orders and service bills.", "staff_route": "/qdynamics-hospitality/pos", "guest_route": None},
		{"name": "housekeeping-laundry", "title": "Housekeeping and laundry", "description": "Coordinate rooms and laundry workflows.", "staff_route": "/qdynamics-hospitality/housekeeping-board", "guest_route": None},
		{"name": "laundry-console", "title": "Laundry console", "description": "Track laundry work through the operations console.", "staff_route": "/qdynamics-hospitality/laundry", "guest_route": None},
		{"name": "self-checkin", "title": "Self check-in", "description": "Review the pre-arrival check-in experience.", "staff_route": None, "guest_route": "/kamra/checkin"},
	]
	for tile in tiles:
		file_name, file_path = find_screen_image(screens_path, tile["name"])
		tile["file_name"] = file_name
		tile["file_exists"] = file_path is not None
		tile["width"] = FALLBACK_SIZE[0]
		tile["height"] = FALLBACK_SIZE[1]
		tile["asset_version"] = "0"
		if file_path:
			tile["width"], tile["height"] = image_size(file_path)
			tile["asset_version"] = str(int(os.path.getmtime(file_path)))
	context.tiles = tiles
	boot = {
		"demo_enabled": enabled,
		"contact_url": CONTACT_URL,
		"hero_file_name": context.hero_file_name,
		"hero_file_exists": context.hero_file_exists,
		"hero_width": context.hero_width,
		"hero_height": context.hero_height,
		"hero_asset_version": context.hero_asset_version,
		"bot_asset_version": context.bot_asset_version,
		"bot_still_asset_version": context.bot_still_asset_version,
		"bubble_asset_version": context.bubble_asset_version,
		"tiles": tiles,
	}
	context.boot = boot
	context.boot_json = boot_json(boot)
	context.landing_css_version = frontend_asset_version("landing.css")
	context.landing_js_version = frontend_asset_version("landing.js")
	return context
