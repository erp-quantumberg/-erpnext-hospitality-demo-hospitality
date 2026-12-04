var playwright = require("/home/vaibhav/tools/node_modules/playwright");

var port = process.argv[2] || "8011";
var base = "http://127.0.0.1:" + port;

var roleIds = ["system-admin", "hotel-admin", "front-desk", "revenue", "finance", "housekeeping"];
var roleEmails = {
	"system-admin": "admin@demo.local",
	"hotel-admin": "gm@demo.local",
	"front-desk": "frontdesk@demo.local",
	"revenue": "revenue@demo.local",
	"finance": "finance@demo.local",
	"housekeeping": "hk@demo.local"
};

var results = [];
var errors = [];

function log(msg) {
	results.push(msg);
	console.log(msg);
}

function fail(msg) {
	errors.push(msg);
	console.error("FAIL: " + msg);
}

function sleep(ms) {
	return new Promise(function (resolve) { setTimeout(resolve, ms); });
}

async function testRole(roleId) {
	var browser = await playwright.chromium.launch({ headless: true });
	var context = await browser.newContext({ viewport: { width: 1366, height: 768 } });
	var page = await context.newPage();

	var consoleErrors = [];
	page.on("console", function (msg) {
		if (msg.type() === "error") {
			consoleErrors.push(msg.text());
		}
	});

	var demoLoginResponse = null;
	page.on("response", function (resp) {
		if (resp.url().indexOf("demo_login") !== -1) {
			demoLoginResponse = { status: resp.status() };
		}
	});

	log("=== Testing role: " + roleId + " ===");

	await page.goto(base + "/demo-login", { waitUntil: "load" });
	await sleep(1000);

	var button = page.locator('[data-role-id="' + roleId + '"]').first();
	var buttonText = (await button.textContent() || "").trim();
	log("Button text: " + buttonText);

	button.click();
	await sleep(3000);

	var finalUrl = page.url();
	log("Final URL: " + finalUrl);

	if (demoLoginResponse) {
		log("demo_login status: " + demoLoginResponse.status);
	}

	var loggedInUser = "Guest";
	var userResp = await page.request.get(base + "/api/method/frappe.auth.get_logged_user");
	var userData = await userResp.json();
	loggedInUser = userData.message || "Guest";
	log("Logged-in user: " + loggedInUser);

	var expectedEmail = roleEmails[roleId];
	if (loggedInUser !== expectedEmail) {
		fail(roleId + ": expected " + expectedEmail + ", got " + loggedInUser);
	}

	if (finalUrl.indexOf("/qdynamics-hospitality") === -1) {
		fail(roleId + ": expected /qdynamics-hospitality in URL, got " + finalUrl);
	}

	if (consoleErrors.length > 0) {
		log("Console errors: " + consoleErrors.join(" | "));
	} else {
		log("No console errors");
	}

	await context.close();
	await browser.close();
	log("");
}

async function run() {
	for (var i = 0; i < roleIds.length; i++) {
		await testRole(roleIds[i]);
	}

	if (errors.length > 0) {
		log("=== SUMMARY: " + errors.length + " FAILURE(S) ===");
		for (var ei = 0; ei < errors.length; ei++) {
			log("FAIL: " + errors[ei]);
		}
		process.exit(1);
	} else {
		log("=== SUMMARY: All six roles passed ===");
	}
}

run();
