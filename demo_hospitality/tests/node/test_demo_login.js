var fs = require("fs");
var jsdom = require("/home/vaibhav/tools/node_modules/jsdom");

var html = '<main>' +
	'<div id="demo-login-error" aria-live="polite"></div>' +
	'<form id="demo-login-form">' +
	'<input id="demo-login-email" value="wrong@example.com">' +
	'<input id="demo-login-password" type="password" value="wrong">' +
	'<button id="demo-password-toggle" type="button" aria-pressed="false">Show</button>' +
	'<button id="demo-typed-submit" type="submit">Sign in</button>' +
	'</form>' +
	'<button class="demo-role-button" data-role-id="front-desk">Front Desk</button>' +
	'<div id="demo-login-data" data-redirect="/qdynamics-hospitality"></div>' +
	'</main>';

var dom = new jsdom.JSDOM(html, {
	runScripts: "dangerously",
	url: "http://erpnext.localhost/demo-login"
});

var window = dom.window;
var success = false;

window.fetch = function (url, options) {
	if (url.indexOf("/api/method/login") !== -1) {
		return Promise.resolve({
			ok: false,
			json: function () {
				return Promise.resolve({ message: "Wrong email or password" });
			}
		});
	}
	if (url.indexOf("demo_login") !== -1) {
		return Promise.resolve({
			json: function () {
				return Promise.resolve({ exception: "Unknown demo role" });
			}
		});
	}
	return Promise.resolve({
		json: function () {
			return Promise.resolve({});
		}
	});
};

var script = fs.readFileSync(
	__dirname + "/../../public/js/demo-login.js",
	"utf8"
);
window.eval(script);

var toggle = window.document.getElementById("demo-password-toggle");
toggle.click();
if (window.document.getElementById("demo-login-password").type !== "text") {
	throw new Error("Password show toggle failed");
}
if (toggle.getAttribute("aria-pressed") !== "true") {
	throw new Error("Password toggle aria-pressed not updated");
}

var form = window.document.getElementById("demo-login-form");
form.dispatchEvent(new window.Event("submit", { bubbles: true, cancelable: true }));

setTimeout(function () {
	var error = window.document.getElementById("demo-login-error").textContent;
	if (error.indexOf("Sign-in could not be completed") === -1) {
		throw new Error("Typed login failure state missing");
	}

	var roleButton = window.document.querySelector(".demo-role-button");
	roleButton.click();
	setTimeout(function () {
		if (roleButton.disabled) {
			throw new Error("Role button remained disabled after handler completion");
		}
		console.log("jsdom demo login assertions passed");
	}, 20);
}, 20);
