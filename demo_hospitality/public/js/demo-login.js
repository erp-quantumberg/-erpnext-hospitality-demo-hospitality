var passwordInput = document.getElementById("demo-login-password");
var passwordToggle = document.getElementById("demo-password-toggle");
var loginForm = document.getElementById("demo-login-form");
var loginSubmit = document.getElementById("demo-typed-submit");
var errorArea = document.getElementById("demo-login-error");
var loginData = document.getElementById("demo-login-data");
var redirectTarget = "/qdynamics-hospitality";
var defaultTarget = "/qdynamics-hospitality";

if (loginData) {
	redirectTarget = loginData.getAttribute("data-redirect") || redirectTarget;
}

function validateRedirect(value) {
	if (!value || value.length > 2048) {
		return defaultTarget;
	}
	var lowerValue = value.toLowerCase();
	if (lowerValue.indexOf("%2f") !== -1 || lowerValue.indexOf("%5c") !== -1) {
		return defaultTarget;
	}
	if (value.indexOf("//") === 0 || value.indexOf("\\") !== -1) {
		return defaultTarget;
	}
	if (value.indexOf("/") !== 0) {
		return defaultTarget;
	}
	var lower = value.toLowerCase();
	if (lower.indexOf("https:") === 0 || lower.indexOf("http:") === 0 || lower.indexOf("javascript:") === 0) {
		return defaultTarget;
	}
	if (value === "/qdynamics-hospitality" || value.indexOf("/qdynamics-hospitality/") === 0 || value === "/kamra" || value.indexOf("/kamra/") === 0) {
		return value;
	}
	return defaultTarget;
}

var initialParams = new URLSearchParams(window.location.search);
var initialRedirect = initialParams.get("redirect-to");
if (initialRedirect) {
	var validatedRedirect = validateRedirect(initialRedirect);
	if (validatedRedirect !== initialRedirect) {
		initialParams.delete("redirect-to");
		var cleanSearch = initialParams.toString();
		var cleanUrl = window.location.pathname;
		if (cleanSearch) {
			cleanUrl = cleanUrl + "?" + cleanSearch;
		}
		window.history.replaceState({}, "", cleanUrl);
		redirectTarget = validatedRedirect;
	} else {
		redirectTarget = validatedRedirect;
	}
} else if (initialParams.has("redirect_to")) {
	initialParams.delete("redirect_to");
	var cleanSearch = initialParams.toString();
	var cleanUrl = window.location.pathname;
	if (cleanSearch) {
		cleanUrl = cleanUrl + "?" + cleanSearch;
	}
	window.history.replaceState({}, "", cleanUrl);
}

function setError(message) {
	errorArea.textContent = message;
}

function navigateReplace(target) {
	window.location.replace(target);
}

if (passwordToggle) {
	passwordToggle.addEventListener("click", function () {
		var showing = passwordInput.type === "text";
		passwordInput.type = showing ? "password" : "text";
		passwordToggle.textContent = showing ? "Show" : "Hide";
		passwordToggle.setAttribute("aria-pressed", showing ? "false" : "true");
	});
}

if (loginForm) {
	loginForm.addEventListener("submit", function (event) {
		event.preventDefault();
		var emailInput = document.getElementById("demo-login-email");
		var email = emailInput.value.trim();
		var password = passwordInput.value;

		setError("");
		loginSubmit.disabled = true;
		loginSubmit.textContent = "Signing in...";

		var formData = new FormData();
		formData.append("usr", email);
		formData.append("pwd", password);
		if (window.csrf_token) {
			formData.append("csrf_token", window.csrf_token);
		}

		fetch("/api/method/login", {
			method: "POST",
			headers: window.csrf_token ? {"X-Frappe-CSRF-Token": window.csrf_token} : {},
			body: formData,
			credentials: "same-origin"
		}).then(function (response) {
			return response.json().then(function (data) {
				data._http_ok = response.ok;
				return data;
			});
		}).then(function (data) {
			if (data && data._http_ok && data.message) {
				passwordInput.value = "";
				navigateReplace(redirectTarget);
				return;
			}
			passwordInput.value = "";
			setError("Sign-in could not be completed. Check your credentials.");
			loginSubmit.disabled = false;
			loginSubmit.textContent = "Sign in";
		}, function () {
			passwordInput.value = "";
			setError("Sign-in could not be completed. Check your credentials.");
			loginSubmit.disabled = false;
			loginSubmit.textContent = "Sign in";
		});
	});
}

function bindRoleButtons() {
	var roleButtons = document.querySelectorAll(".demo-role-button");
	for (var roleIndex = 0; roleIndex < roleButtons.length; roleIndex++) {
		roleButtons[roleIndex].addEventListener("click", function () {
		var button = this;
		var roleId = button.getAttribute("data-role-id");
		var originalText = button.textContent;
		setError("");
		button.disabled = true;
		button.textContent = "Signing in...";

		var formData = new FormData();
		formData.append("role_id", roleId);
		if (window.csrf_token) {
			formData.append("csrf_token", window.csrf_token);
		}

		fetch("/api/method/demo_hospitality.accounts_api.demo_login", {
			method: "POST",
			headers: window.csrf_token ? {"X-Frappe-CSRF-Token": window.csrf_token} : {},
			body: formData,
			credentials: "same-origin"
		}).then(function (response) {
			return response.json();
		}).then(function (data) {
			if (data.message && data.message.redirect_to) {
				passwordInput.value = "";
				navigateReplace(redirectTarget);
				return;
			}
			setError("Sign-in could not be completed.");
			button.disabled = false;
			button.textContent = originalText;
		}, function () {
			setError("Sign-in could not be completed.");
			button.disabled = false;
			button.textContent = originalText;
		});
		});
	}
}

bindRoleButtons();

if (!document.querySelector(".demo-role-card")) {
	fetch("/api/method/demo_hospitality.accounts_api.get_demo_accounts", {
		credentials: "same-origin"
	}).then(function (response) {
		return response.json();
	}).then(function (data) {
		if (!data.message || data.message.length === 0) {
			return;
		}
		var column = document.querySelector(".demo-login-column");
		if (!column) {
			return;
		}
		var card = document.createElement("section");
		card.className = "demo-role-card";
		card.innerHTML = '<div class="demo-role-notice"><p>This is a shared demo with sample data. Do not enter real guest, payment or confidential information.</p></div><h2>DEMO QUICK LOGIN</h2><p class="demo-role-intro">Select a role to sign in instantly</p><div class="demo-role-grid"></div><p class="demo-role-footer">Demo access is intended for evaluation environments only.</p>';
		var grid = card.querySelector(".demo-role-grid");
		for (var accountIndex = 0; accountIndex < data.message.length; accountIndex++) {
			var account = data.message[accountIndex];
			var button = document.createElement("button");
			button.type = "button";
			button.className = "demo-role-button";
			button.setAttribute("data-role-id", account.role_id);
			button.innerHTML = '<span class="demo-role-dot" aria-hidden="true"></span><span>' + account.label + '</span>';
			grid.appendChild(button);
		}
		column.appendChild(card);
		bindRoleButtons();
	});
}

window.addEventListener("pageshow", function (event) {
	if (!event.persisted) {
		return;
	}
	if (passwordInput) {
		passwordInput.value = "";
	}
	fetch("/api/method/frappe.auth.get_logged_user", {
		credentials: "same-origin"
	}).then(function (response) {
		return response.json();
	}).then(function (data) {
		if (data.message && data.message !== "Guest") {
			navigateReplace(redirectTarget);
		}
	}, function () {
		return;
	});
});
