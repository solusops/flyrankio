// Sticky-header helpers: shadow once scrolled + nav highlighting (scrollspy).
// Deliberately tiny and dependency-free. See assignments/W05-explain-it/explain-it.md.
(function () {
  var header = document.getElementById("siteHeader");
  var links = Array.prototype.slice.call(document.querySelectorAll("[data-spy]"));
  var sections = links
    .map(function (a) { return document.getElementById(a.getAttribute("data-spy")); })
    .filter(Boolean);

  function onScroll() {
    header.classList.toggle("scrolled", window.scrollY > 8);
    var current = null;
    sections.forEach(function (s) {
      if (s.getBoundingClientRect().top <= 140) current = s.id;
    });
    links.forEach(function (a) {
      a.classList.toggle("active", a.getAttribute("data-spy") === current);
    });
  }

  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();
})();

// Contact form (Week 6): POST JSON to the site's own server (/api/contact).
(function () {
  var form = document.getElementById("contactForm");
  if (!form) return;
  var status = document.getElementById("formStatus");
  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var data = {
      name: form.name.value.trim(),
      email: form.email.value.trim(),
      message: form.message.value.trim()
    };
    status.textContent = "Sending…";
    fetch("/api/contact", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data)
    }).then(function (res) {
      return res.json().then(function (body) { return { ok: res.ok, body: body }; });
    }).then(function (r) {
      if (r.ok) {
        status.textContent = "Thanks - message received (reference " + r.body.id + ").";
        form.reset();
      } else {
        status.textContent = "Could not send: " + (r.body.error || "please check the fields and try again.");
      }
    }).catch(function () {
      status.textContent = "Could not send: network/server error. Please email me directly.";
    });
  });
})();
