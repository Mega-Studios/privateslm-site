// The prompt box (scripts/layout.py). Omnimo has no web version: the text is copied to
// the clipboard and a dialog offers the apps. Nothing typed here is sent anywhere.
(function () {
  var dialog = document.getElementById("get-app");
  document.querySelectorAll("form[data-composer]").forEach(function (form) {
    var box = form.querySelector("textarea");
    var chips = form.nextElementSibling;
    if (chips && chips.classList.contains("chips")) {
      chips.addEventListener("click", function (e) {
        var b = e.target.closest("button[data-prompt]");
        if (!b) return;
        box.value = b.getAttribute("data-prompt");
        box.focus();
      });
    }
    box.addEventListener("keydown", function (e) {
      if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); form.requestSubmit(); }
    });
    form.addEventListener("submit", function (e) {
      if (!dialog || !dialog.showModal) return;
      e.preventDefault();
      var text = box.value.trim();
      var model = form.querySelector("select");
      var choice = dialog.querySelector(".choice");
      choice.textContent = model ? choice.getAttribute("data-label") + ": " + model.value : "";
      var done = function (ok) { dialog.classList.toggle("has-text", ok); dialog.showModal(); };
      if (!text || !navigator.clipboard) return done(false);
      navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(false); });
    });
  });
  if (dialog) dialog.addEventListener("click", function (e) { if (e.target === dialog) dialog.close(); });
  // The blog's list: a search box that needs JavaScript, so JavaScript adds it.
  var list = document.querySelector(".page > .wrap > .post-list");
  if (list && list.children.length > 9) {
    var find = document.createElement("input");
    find.type = "search"; find.className = "find"; find.placeholder = "Search posts";
    find.setAttribute("aria-label", "Search posts");
    list.before(find);
    find.addEventListener("input", function () {
      var q = find.value.trim().toLowerCase();
      Array.prototype.forEach.call(list.children, function (c) { c.hidden = c.textContent.toLowerCase().indexOf(q) < 0; });
    });
  }
  // One open menu at a time; a press elsewhere or Escape closes it.
  var menus = document.querySelectorAll("details.pick");
  document.addEventListener("click", function (e) {
    menus.forEach(function (d) { if (d.open && !d.contains(e.target)) d.open = false; });
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") menus.forEach(function (d) { d.open = false; });
  });
})();
