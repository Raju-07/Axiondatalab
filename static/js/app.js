/* Minimal client-side interactions: theme toggle & mobile navigation menu. */
(function () {
  "use strict";

  var STORAGE_KEY = "axion_theme";

  function updateThemeButtons(isDark) {
    var toggles = document.querySelectorAll("[data-theme-toggle]");
    toggles.forEach(function (btn) {
      btn.setAttribute("aria-pressed", isDark ? "true" : "false");
      btn.setAttribute(
        "aria-label",
        isDark ? "Switch to light mode" : "Switch to dark mode"
      );
      var sunIcon = btn.querySelector("[data-icon-sun]");
      var moonIcon = btn.querySelector("[data-icon-moon]");
      if (sunIcon && moonIcon) {
        sunIcon.classList.toggle("hidden", !isDark);
        moonIcon.classList.toggle("hidden", isDark);
      }
    });
  }

  function applyTheme(mode) {
    var isDark = mode === "dark";
    document.documentElement.classList.toggle("dark", isDark);
    try {
      localStorage.setItem(STORAGE_KEY, mode);
    } catch (err) {
      /* ignore storage errors */
    }
    updateThemeButtons(isDark);
  }

  document.addEventListener("DOMContentLoaded", function () {
    var isDark = document.documentElement.classList.contains("dark");
    updateThemeButtons(isDark);

    document.querySelectorAll("[data-theme-toggle]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var next = document.documentElement.classList.contains("dark")
          ? "light"
          : "dark";
        applyTheme(next);
      });
    });

    var menuBtn = document.querySelector("[data-mobile-menu-toggle]");
    var mobileMenu = document.querySelector("[data-mobile-menu]");
    if (menuBtn && mobileMenu) {
      var openIcon = menuBtn.querySelector("[data-menu-open-icon]");
      var closeIcon = menuBtn.querySelector("[data-menu-close-icon]");

      menuBtn.addEventListener("click", function () {
        var isExpanded = menuBtn.getAttribute("aria-expanded") === "true";
        var nextExpanded = !isExpanded;
        menuBtn.setAttribute("aria-expanded", nextExpanded ? "true" : "false");
        mobileMenu.classList.toggle("hidden", !nextExpanded);
        if (openIcon && closeIcon) {
          openIcon.classList.toggle("hidden", nextExpanded);
          closeIcon.classList.toggle("hidden", !nextExpanded);
        }
      });
    }
  });
})();
