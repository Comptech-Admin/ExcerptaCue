// Before anything is drawn: open the language chosen earlier, or else the browser's.
(function () {
  var known = LANGUAGES, chosen = null;
  try { chosen = localStorage.getItem("excerptacue-language"); } catch (e) { /* storage is off */ }
  if (known.indexOf(chosen) < 0) {
    chosen = (navigator.languages || [navigator.language])
      .map(function (tag) { return tag.toLowerCase().split("-")[0]; })
      .find(function (code) { return known.indexOf(code) >= 0; });
  }
  if (chosen && chosen !== "en") location.replace(chosen + "/" + location.search + location.hash);
})();
