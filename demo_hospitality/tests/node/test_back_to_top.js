var fs = require("fs");
var jsdom = require("/home/vaibhav/tools/node_modules/jsdom");

var script = fs.readFileSync(
	__dirname + "/../../public/js/landing.js",
	"utf8"
);

var html = '<div id="demo-landing">' +
	'<a class="brand" href="/" aria-label="Quantumberg Hospitality, back to top">' +
	'<span class="brand-card"><img src="/logo.png" width="100" height="20" alt="Quantumberg"></span>' +
	'</a>' +
	'<nav class="desktop-nav"><a href="#home">Home</a><a href="#features">Features</a></nav>' +
	'<button id="demo-menu-button" type="button" aria-expanded="false" aria-controls="demo-mobile-menu">menu</button>' +
	'<div id="demo-mobile-menu" hidden><nav><a href="#home">Home</a></nav></div>' +
	'<main><h1 id="main-heading" tabindex="-1">Heading</h1></main>' +
	'<footer><a class="footer-logo-card" href="/" aria-label="Quantumberg Hospitality, back to top">' +
	'<img src="/logo.png" width="100" height="20" alt="Quantumberg"></a>' +
	'<a href="#home">Home</a></footer>' +
	'</div>';

function makeDom(reduced) {
	var dom = new jsdom.JSDOM(html, {
		runScripts: "dangerously",
		url: "http://erpnext.localhost/#home"
	});
	var window = dom.window;
	window.scrollCalls = [];
	window.scrollTo = function (options) {
		window.scrollCalls.push(options);
	};
	if (reduced) {
		window.matchMedia = function () {
			return { matches: true };
		};
	}
	window.eval(script);
	return dom;
}

function assert(condition, message) {
	if (!condition) {
		throw new Error(message);
	}
}

function clickAndCheck(window, link, behavior) {
	var heading = window.document.getElementById("main-heading");
	var lengthBefore = window.scrollCalls.length;
	var event = new window.MouseEvent("click", { bubbles: true, cancelable: true });
	link.dispatchEvent(event);
	assert(event.defaultPrevented, "click should be prevented for " + link.className);
	assert(window.scrollCalls.length === lengthBefore + 1, "scrollTo should be called once");
	var options = window.scrollCalls[window.scrollCalls.length - 1];
	assert(options.top === 0, "scroll top should be 0");
	assert(options.behavior === behavior, "behavior should be " + behavior);
	assert(window.document.activeElement === heading, "heading should receive focus");
	assert(window.location.hash === "", "hash should be cleared");
}

var smoothDom = makeDom(false);
var smoothWindow = smoothDom.window;
var brandLink = smoothWindow.document.querySelector(".brand");
var footerLink = smoothWindow.document.querySelector(".footer-logo-card");
var homeLinks = smoothWindow.document.querySelectorAll('a[href="#home"]');

assert(brandLink.getAttribute("aria-label") === "Quantumberg Hospitality, back to top", "header logo label");
assert(footerLink.getAttribute("aria-label") === "Quantumberg Hospitality, back to top", "footer logo label");
assert(brandLink.getAttribute("href") === "/", "header logo href");
assert(footerLink.getAttribute("href") === "/", "footer logo href");
assert(homeLinks.length === 3, "three Home links expected");

clickAndCheck(smoothWindow, brandLink, "smooth");
clickAndCheck(smoothWindow, footerLink, "smooth");
clickAndCheck(smoothWindow, homeLinks[0], "smooth");
clickAndCheck(smoothWindow, homeLinks[2], "smooth");

var reducedDom = makeDom(true);
var reducedWindow = reducedDom.window;
clickAndCheck(reducedWindow, reducedWindow.document.querySelector(".brand"), "auto");

smoothWindow.close();
reducedWindow.close();

console.log("jsdom back to top assertions passed");
