var fs = require("fs");
var path = require("path");

var htmlPath = process.argv[2];
if (!htmlPath) {
	throw new Error("HTML path required");
}

var html = fs.readFileSync(htmlPath, "utf8");

function requireMarker(marker, label) {
	if (html.indexOf(marker) === -1) {
		throw new Error("Missing " + label);
	}
}

function forbidMarker(marker, label) {
	if (html.indexOf(marker) !== -1) {
		throw new Error("Forbidden " + label + ": " + marker);
	}
}

if (html.indexOf("{{") !== -1 || html.indexOf("{%") !== -1) {
	throw new Error("Unrendered Jinja remains");
}

var h1Count = (html.match(/<h1/g) || []).length;
if (h1Count !== 1) {
	throw new Error("Expected exactly one H1");
}

requireMarker("<!DOCTYPE html>", "standalone doctype");
requireMarker('id="demo-landing"', "landing root");
requireMarker('id="demo-menu-button"', "mobile menu button");
requireMarker('id="demo-mobile-menu"', "mobile menu panel");
requireMarker("Open Demo App", "hero call to action");
requireMarker('class="footer-attribution"', "footer attribution");
requireMarker("Hospitality Management", "hero badge");
requireMarker("Explore", "explore label");

for (var markerIndex = 0; markerIndex < ["page-content-wrapper", "Powered by", "web-footer"].length; markerIndex++) {
	var chromeMarker = ["page-content-wrapper", "Powered by", "web-footer"][markerIndex];
	if (html.indexOf(chromeMarker) !== -1) {
		throw new Error("Frappe chrome found: " + chromeMarker);
	}
}

forbidMarker("Demo access", "Demo access visible text");
forbidMarker('id="demo-access"', "Demo access section id");
forbidMarker('href="#demo-access"', "Demo access anchor");

for (var emailIndex = 0; emailIndex < ["@demo.local"].length; emailIndex++) {
	if (html.indexOf(["@demo.local"][emailIndex]) !== -1) {
		throw new Error("Email address found in landing HTML");
	}
}

for (var pwdIndex = 0; pwdIndex < ["@123"].length; pwdIndex++) {
	if (html.indexOf(["@123"][pwdIndex]) !== -1) {
		throw new Error("Password found in landing HTML");
	}
}

var withoutAttribution = html.replace(/<div class="footer-attribution">[\s\S]*?<\/div>/, "");
var textOnly = withoutAttribution.replace(/<[^>]*>/g, " ");
if (textOnly.toLowerCase().indexOf("kamra") !== -1) {
	throw new Error("Kamra text found outside footer attribution");
}

if (html.indexOf("will appear here") !== -1) {
	throw new Error("Screenshot placeholder remains in rendered page");
}

var cssPath = path.resolve(__dirname, "../../public/css/landing.css");
var css = fs.readFileSync(cssPath, "utf8");
if (css.indexOf("#demo-landing") === -1) {
	throw new Error("Landing CSS is not scoped");
}
if (css.indexOf("linear-gradient") === -1 && html.indexOf("linear-gradient") === -1) {
	throw new Error("Gradient missing");
}

console.log("Landing static assertions passed");
