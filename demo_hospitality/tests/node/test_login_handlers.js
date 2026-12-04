var fs = require("fs");
var jsdom = require("/home/vaibhav/tools/node_modules/jsdom");

var html = '<div id="demo-landing">' +
	'<button id="demo-menu-button" class="menu-button" type="button" aria-expanded="false" aria-controls="demo-mobile-menu" aria-label="Open menu">' +
	'<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"></path></svg>' +
	'</button>' +
	'<div id="demo-mobile-menu" class="mobile-menu" hidden>' +
	'<nav aria-label="Mobile">' +
	'<a href="#home">Home</a>' +
	'<a href="#features">Features</a>' +
	'<a href="#explore">Explore</a>' +
	'<a class="button button-primary" href="/demo-login">Open Demo App</a>' +
	'</nav>' +
	'</div>' +
	'</div>';

var dom = new jsdom.JSDOM(html, {
	runScripts: "dangerously",
	url: "http://erpnext.localhost/"
});

var window = dom.window;

var script = fs.readFileSync(
	__dirname + "/../../public/js/landing.js",
	"utf8"
);
window.eval(script);

var menuButton = window.document.getElementById("demo-menu-button");
var mobileMenu = window.document.getElementById("demo-mobile-menu");

if (!menuButton) {
	throw new Error("Menu button not found");
}
if (!mobileMenu) {
	throw new Error("Mobile menu not found");
}

if (menuButton.getAttribute("aria-expanded") !== "false") {
	throw new Error("Menu button should start collapsed");
}

if (!mobileMenu.hasAttribute("hidden")) {
	throw new Error("Mobile menu should start hidden");
}

menuButton.click();

if (menuButton.getAttribute("aria-expanded") !== "true") {
	throw new Error("Menu button aria-expanded not updated on click");
}

if (mobileMenu.hasAttribute("hidden")) {
	throw new Error("Mobile menu did not open on click");
}

menuButton.click();

if (menuButton.getAttribute("aria-expanded") !== "false") {
	throw new Error("Menu button aria-expanded not updated on second click");
}

if (!mobileMenu.hasAttribute("hidden")) {
	throw new Error("Mobile menu did not close on second click");
}

var exploreLink = mobileMenu.querySelector('a[href="#explore"]');
if (!exploreLink) {
	throw new Error("Explore link not found in mobile menu");
}

var galleryLink = mobileMenu.querySelector('a[href="#gallery"]');
if (galleryLink) {
	throw new Error("Gallery link should not be in mobile menu");
}

var demoAccessLink = mobileMenu.querySelector('a[href="#demo-access"]');
if (demoAccessLink) {
	throw new Error("Demo access link should not be in mobile menu");
}

var copyButton = window.document.querySelector("[data-copy]");
if (copyButton) {
	throw new Error("Copy button should not exist on landing page");
}

var roleButton = window.document.querySelector("[data-role-id]");
if (roleButton) {
	throw new Error("Role sign-in button should not exist on landing page");
}

console.log("jsdom landing menu assertions passed");
