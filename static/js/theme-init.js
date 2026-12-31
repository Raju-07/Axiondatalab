/* Runs synchronously in <head> to apply stored theme before first paint (zero FOUC). */
(function () {
  try {
    var stored = localStorage.getItem("axion_theme");
    if (stored === "dark") {
      document.documentElement.classList.add("dark");
    } else if (stored === "light") {
      document.documentElement.classList.remove("dark");
    } else if (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches) {
      // Light mode is the default corporate presentation; only switch on explicit user toggle.
      document.documentElement.classList.remove("dark");
    }
  } catch (err) {
    /* localStorage unavailable */
  }
})();
