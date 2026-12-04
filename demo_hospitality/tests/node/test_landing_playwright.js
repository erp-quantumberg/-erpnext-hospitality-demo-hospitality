var fs = require("fs");
var path = require("path");
var playwright = require("/home/vaibhav/tools/node_modules/playwright");

var htmlPath = process.argv[2];
if (!htmlPath) {
	throw new Error("HTML path required");
}

var html = fs.readFileSync(htmlPath, "utf8");
var cssPath = path.resolve(__dirname, "../../public/css/landing.css");
var jsPath = path.resolve(__dirname, "../../public/js/landing.js");
var css = fs.readFileSync(cssPath, "utf8");
var js = fs.readFileSync(jsPath, "utf8");

html = html.replace(/<link rel="stylesheet"[^>]*>/, "<style>" + css + "</style>");
html = html.replace(/<script[^>]*src="[^"]*landing\.js[^"]*"[^>]*><\/script>/, "");
html = html.replace(/src="\/assets\/demo_hospitality\/images\/([^"?]+)(?:\?[^"]*)?"/g, function (match, relativePath) {
	var imagePath = path.resolve(__dirname, "../../public/images", relativePath);
	if (!fs.existsSync(imagePath)) {
		return match;
	}
	return 'src="data:image/png;base64,' + fs.readFileSync(imagePath).toString("base64") + '"';
});
html = html.replace("</body>", "<script>" + js + "</script></body>");

async function run() {
	var browser = await playwright.chromium.launch({ headless: true });
	var page = await browser.newPage({ viewport: { width: 320, height: 800 } });
	await page.setContent(html);

	var h1Count = await page.locator("h1").count();
	if (h1Count !== 1) {
		throw new Error("Expected exactly one H1");
	}

	var gradient = await page.locator(".button-primary").first().evaluate(function (element) {
		return getComputedStyle(element).backgroundImage;
	});
	if (gradient.indexOf("linear-gradient") === -1) {
		throw new Error("Gradient missing");
	}

	var badge = await page.locator(".pill").textContent();
	if (badge.indexOf("Hospitality Management") === -1) {
		throw new Error("Badge should say Hospitality Management");
	}

	var demoAccess = await page.evaluate(function () {
		return document.body.textContent.indexOf("Demo access") !== -1;
	});
	if (demoAccess) {
		throw new Error("Demo access text should not be present");
	}

	var galleryLabel = await page.evaluate(function () {
		var navLinks = document.querySelectorAll(".desktop-nav a, .mobile-menu a, .footer-grid ul a");
		for (var i = 0; i < navLinks.length; i++) {
			if (navLinks[i].textContent.trim() === "Gallery") {
				return true;
			}
		}
		return false;
	});
	if (galleryLabel) {
		throw new Error("Gallery label should not be in navigation or footer");
	}

	var exploreCount = await page.locator('a[href="#explore"]').count();
	if (exploreCount < 3) {
		throw new Error("Expected at least 3 Explore links (nav, mobile, footer)");
	}

	var emails = await page.evaluate(function () {
		return document.body.textContent.indexOf("@demo.local") !== -1;
	});
	if (emails) {
		throw new Error("Email addresses should not be in landing page");
	}

	var passwords = await page.evaluate(function () {
		return document.body.textContent.indexOf("@123") !== -1;
	});
	if (passwords) {
		throw new Error("Passwords should not be in landing page");
	}

	var widths = [320, 375, 768, 1366];
	for (var widthIndex = 0; widthIndex < widths.length; widthIndex++) {
		var width = widths[widthIndex];
		await page.setViewportSize({ width: width, height: 800 });
		var overflow = await page.evaluate(function () {
			return document.documentElement.scrollWidth > document.documentElement.clientWidth;
		});
		if (overflow) {
			throw new Error("Horizontal scroll at " + width + "px");
		}
	}

	await page.setViewportSize({ width: 320, height: 800 });
	var menuButton = page.locator("#demo-menu-button");
	var mobileMenu = page.locator("#demo-mobile-menu");
	if (!(await menuButton.isVisible())) {
		throw new Error("Mobile menu button hidden at 320px");
	}
	await menuButton.click();
	if (await mobileMenu.evaluate(function (element) { return element.hasAttribute("hidden"); })) {
		throw new Error("Mobile menu did not open");
	}
	if ((await menuButton.getAttribute("aria-expanded")) !== "true") {
		throw new Error("Mobile menu aria-expanded not updated");
	}
	await page.keyboard.press("Escape");
	if (!(await mobileMenu.evaluate(function (element) { return element.hasAttribute("hidden"); }))) {
		throw new Error("Mobile menu did not close on Escape");
	}

	var reachedMainButton = false;
	for (var tabIndex = 0; tabIndex < 25; tabIndex++) {
		await page.keyboard.press("Tab");
		reachedMainButton = await page.evaluate(function () {
			var active = document.activeElement;
			return active && active.textContent.trim() === "Open Demo App";
		});
		if (reachedMainButton) {
			break;
		}
	}
	if (!reachedMainButton) {
		throw new Error("Tab order did not reach the main button");
	}

	await page.waitForFunction(function () {
		var images = document.querySelectorAll("img");
		for (var imageIndex = 0; imageIndex < images.length; imageIndex++) {
			if (!images[imageIndex].complete) {
				return false;
			}
		}
		return true;
	});

	var brokenImages = await page.evaluate(function () {
		var images = document.querySelectorAll("img");
		var count = 0;
		for (var imageIndex = 0; imageIndex < images.length; imageIndex++) {
			if (!images[imageIndex].complete || images[imageIndex].naturalWidth === 0) {
				count++;
			}
		}
		return count;
	});
	if (brokenImages !== 0) {
		throw new Error("Broken image count: " + brokenImages);
	}

	await page.setViewportSize({ width: 1366, height: 768 });
	if (await menuButton.isVisible()) {
		throw new Error("Mobile menu button visible at desktop width");
	}
	if (!(await page.locator(".desktop-nav").isVisible())) {
		throw new Error("Desktop navigation hidden at desktop width");
	}

	await browser.close();
	console.log("Playwright landing assertions passed");
}

run();
