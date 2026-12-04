function closeMenu() {
	var menuButton = document.getElementById("demo-menu-button");
	var menu = document.getElementById("demo-mobile-menu");
	if (!menuButton || !menu) {
		return;
	}
	menu.setAttribute("hidden", "hidden");
	menuButton.setAttribute("aria-expanded", "false");
	menuButton.setAttribute("aria-label", "Open menu");
}

function bindMenu() {
	var menuButton = document.getElementById("demo-menu-button");
	var menu = document.getElementById("demo-mobile-menu");
	if (!menuButton || !menu) {
		return;
	}
	menuButton.addEventListener("click", function () {
		var expanded = menuButton.getAttribute("aria-expanded") === "true";
		if (expanded) {
			closeMenu();
			return;
		}
		menu.removeAttribute("hidden");
		menuButton.setAttribute("aria-expanded", "true");
		menuButton.setAttribute("aria-label", "Close menu");
	});
	var links = menu.querySelectorAll("a");
	for (var index = 0; index < links.length; index++) {
		links[index].addEventListener("click", function () {
			closeMenu();
		});
	}
	document.addEventListener("keydown", function (event) {
		if (event.key !== "Escape") {
			return;
		}
		if (menuButton.getAttribute("aria-expanded") !== "true") {
			return;
		}
		closeMenu();
		menuButton.focus();
	});
}

bindMenu();

function prefersReducedMotion() {
	return !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
}

function focusMainHeading() {
	var heading = document.getElementById("main-heading");
	if (!heading) {
		return;
	}
	heading.focus({ preventScroll: true });
}

function scrollLandingToTop() {
	var behavior = prefersReducedMotion() ? "auto" : "smooth";
	if (typeof window.scrollTo === "function") {
		window.scrollTo({ top: 0, left: 0, behavior: behavior });
	}
	focusMainHeading();
}

function bindBackToTop() {
	var links = document.querySelectorAll('.brand, .footer-logo-card, a[href="#home"]');
	for (var index = 0; index < links.length; index++) {
		links[index].addEventListener("click", function (event) {
			event.preventDefault();
			if (window.location.hash) {
				window.history.replaceState(null, "", window.location.pathname + window.location.search);
			}
			scrollLandingToTop();
		});
	}
}

bindBackToTop();

