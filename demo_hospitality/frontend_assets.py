import hashlib
import json
import os

ASSETS_DIR = os.path.abspath(
	os.path.join(os.path.dirname(__file__), "public", "frontend", "assets")
)


def boot_json(data):
	return json.dumps(data, separators=(",", ":")).replace("<", "\\u003c")


def frontend_asset_version(*names):
	digest = hashlib.sha256()
	for name in names:
		digest.update(name.encode("utf-8"))
		path = os.path.join(ASSETS_DIR, name)
		try:
			with open(path, "rb") as asset_file:
				for chunk in iter(lambda: asset_file.read(65536), b""):
					digest.update(chunk)
		except OSError:
			digest.update(b"missing")
	return digest.hexdigest()[:10]
