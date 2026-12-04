if (window.location.pathname === "/login") {
	fetch("/api/method/demo_hospitality.accounts_api.get_demo_accounts", {
		credentials: "same-origin"
	}).then(function (response) {
		return response.json();
	}).then(function (data) {
		if (!data.message || data.message.length === 0) {
			return;
		}

		var target = document.querySelector(".auth-wrapper");
		if (!target) {
			target = document.querySelector(".login-right");
		}
		if (!target) {
			return;
		}

		var container = document.createElement("div");
		container.className = "demo-role-tiles";
		var heading = document.createElement("p");
		heading.className = "demo-role-heading";
		heading.textContent = "Demo accounts. Shared sample data.";
		container.appendChild(heading);

		for (var roleIndex = 0; roleIndex < data.message.length; roleIndex++) {
			var role = data.message[roleIndex];
			var button = document.createElement("button");
			button.type = "button";
			button.className = "demo-role-button";
			button.setAttribute("data-role-id", role.role_id);
			button.textContent = role.label;
			button.title = role.capability;
			button.addEventListener("click", function () {
				var roleId = this.getAttribute("data-role-id");
				var formData = new FormData();
				formData.append("role_id", roleId);
				fetch("/api/method/demo_hospitality.accounts_api.demo_login", {
					method: "POST",
					headers: {
						"X-Frappe-CSRF-Token": window.csrf_token || ""
					},
					body: formData,
					credentials: "same-origin"
				}).then(function (response) {
					return response.json();
				}).then(function (result) {
					if (result.message && result.message.redirect_to) {
						window.location.href = result.message.redirect_to;
					}
				});
			});
			container.appendChild(button);
		}

		target.insertBefore(container, target.firstChild);
	});
}
