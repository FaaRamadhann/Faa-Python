/* Faa Python3 — interaksi dokumentasi */
(function () {
  "use strict";

  var body = document.body;
  var header = document.querySelector(".site-header");
  var navToggle = document.getElementById("navToggle");
  var backdrop = document.getElementById("navBackdrop");
  var sidebar = document.getElementById("sidebar");
  var search = document.getElementById("search");
  var navEmpty = document.getElementById("navEmpty");
  var toc = document.getElementById("toc");
  var progress = document.getElementById("progress");
  var toTop = document.getElementById("toTop");
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  var isEN = (document.documentElement.lang || "id").toLowerCase().indexOf("en") === 0;
  var i18n = isEN
    ? {
        navOpen: "Open navigation",
        navClose: "Close navigation",
        anchor: "Link to section ",
        copy: "Copy",
        copied: "Copied",
        failed: "Failed"
      }
    : {
        navOpen: "Buka navigasi",
        navClose: "Tutup navigasi",
        anchor: "Tautan ke bagian ",
        copy: "Salin",
        copied: "Tersalin",
        failed: "Gagal"
      };

  /* ---------------------------------------------------------------- mobile nav */

  function setNav(open) {
    body.classList.toggle("nav-open", open);
    if (navToggle) {
      navToggle.setAttribute("aria-expanded", open ? "true" : "false");
      navToggle.setAttribute("aria-label", open ? i18n.navClose : i18n.navOpen);
    }
    if (backdrop) {
      backdrop.hidden = false;
    }
  }

  if (navToggle) {
    navToggle.addEventListener("click", function () {
      setNav(!body.classList.contains("nav-open"));
    });
  }

  if (backdrop) {
    backdrop.addEventListener("click", function () {
      setNav(false);
    });
  }

  if (sidebar) {
    sidebar.addEventListener("click", function (event) {
      if (event.target.closest("a") && window.innerWidth <= 880) {
        setNav(false);
      }
    });
  }

  /* ------------------------------------------------------------ language toggle */

  var langToggle = document.querySelector(".lang-toggle");

  if (langToggle) {
    var currentLang = langToggle.getAttribute("data-current") || "id";
    var path = window.location.pathname;

    function showEnglish(target) {
      currentLang = "en";
      langToggle.setAttribute("data-current", "en");
      langToggle.setAttribute("href", target);
      langToggle.setAttribute("hreflang", "id");
      langToggle.setAttribute("lang", "id");
      langToggle.setAttribute("aria-label", "Switch language to Indonesian");
      langToggle.setAttribute("title", "Switch to Indonesian");
    }

    // On a localized 404 page, reflect the language of the requested path.
    if (currentLang === "id" && path.indexOf("/pre/en") === 0) {
      showEnglish("/pre");
    } else if (
      currentLang === "id" &&
      path.indexOf("/pre") === 0 &&
      langToggle.getAttribute("href") === "/en"
    ) {
      langToggle.setAttribute("href", "/pre/en");
    } else if (
      currentLang === "id" &&
      path.indexOf("/en") === 0 &&
      langToggle.getAttribute("href") === "/en"
    ) {
      showEnglish("/");
    }

    langToggle.addEventListener("click", function (event) {
      if (
        event.defaultPrevented ||
        event.button !== 0 ||
        event.metaKey ||
        event.ctrlKey ||
        event.shiftKey ||
        event.altKey
      ) {
        return;
      }

      event.preventDefault();
      var target = langToggle.getAttribute("href");
      langToggle.setAttribute("data-current", currentLang === "id" ? "en" : "id");

      window.setTimeout(function () {
        window.location.href = target;
      }, reduceMotion ? 0 : 170);
    });
  }

  /* ---------------------------------------------------------------- anchors */

  document.querySelectorAll(".prose section").forEach(function (section) {
    var title = section.querySelector("h2");
    if (!title || !section.id) return;
    var link = document.createElement("a");
    link.className = "anchor";
    link.href = "#" + section.id;
    link.setAttribute("aria-label", i18n.anchor + title.textContent.trim());
    link.textContent = "#";
    title.appendChild(link);
  });

  /* ------------------------------------------------------------ code copy UI */

  document.querySelectorAll(".prose pre").forEach(function (pre) {
    var lang = pre.getAttribute("data-lang") || "code";
    var wrap = document.createElement("div");
    wrap.className = "code";

    var head = document.createElement("div");
    head.className = "code-head";

    var label = document.createElement("span");
    label.className = "lang";
    label.textContent = lang;

    var spacer = document.createElement("span");
    spacer.className = "spacer";

    var button = document.createElement("button");
    button.type = "button";
    button.className = "copy";
    button.innerHTML =
      '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" ' +
      'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
      '<rect x="9" y="9" width="11" height="11" rx="2"></rect>' +
      '<path d="M5 15V5a2 2 0 0 1 2-2h10"></path></svg><span>' + i18n.copy + '</span>';

    button.addEventListener("click", function () {
      var code = pre.querySelector("code");
      var text = code ? code.innerText : pre.innerText;
      var done = function () {
        button.classList.add("done");
        button.querySelector("span").textContent = i18n.copied;
        window.setTimeout(function () {
          button.classList.remove("done");
          button.querySelector("span").textContent = i18n.copy;
        }, 1600);
      };

      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(done, fallback);
      } else {
        fallback();
      }

      function fallback() {
        var area = document.createElement("textarea");
        area.value = text;
        area.setAttribute("readonly", "");
        area.style.position = "fixed";
        area.style.opacity = "0";
        document.body.appendChild(area);
        area.select();
        try {
          document.execCommand("copy");
          done();
        } catch (error) {
          button.querySelector("span").textContent = i18n.failed;
        }
        document.body.removeChild(area);
      }
    });

    head.appendChild(label);
    head.appendChild(spacer);
    head.appendChild(button);

    pre.parentNode.insertBefore(wrap, pre);
    wrap.appendChild(head);
    wrap.appendChild(pre);
  });

  /* --------------------------------------------------------------- table wrap */

  document.querySelectorAll(".prose table").forEach(function (table) {
    if (table.parentElement.classList.contains("table-wrap")) return;
    var wrap = document.createElement("div");
    wrap.className = "table-wrap";
    table.parentNode.insertBefore(wrap, table);
    wrap.appendChild(table);
  });

  /* ---------------------------------------------------------------- scrollspy */

  var links = Array.prototype.slice.call(document.querySelectorAll("#toc a[href^='#']"));
  var sections = links
    .map(function (link) {
      return document.getElementById(link.getAttribute("href").slice(1));
    })
    .filter(Boolean);

  var activeId = "";

  function setActive(id) {
    if (!id || id === activeId) return;
    activeId = id;
    links.forEach(function (link) {
      link.classList.toggle("active", link.getAttribute("href") === "#" + id);
    });
  }

  if ("IntersectionObserver" in window && sections.length) {
    var visible = new Map();
    var observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            visible.set(entry.target.id, entry.boundingClientRect.top);
          } else {
            visible.delete(entry.target.id);
          }
        });

        if (visible.size) {
          var best = null;
          visible.forEach(function (top, id) {
            if (best === null || top < visible.get(best)) best = id;
          });
          setActive(best);
        }
      },
      { rootMargin: "-18% 0px -68% 0px", threshold: 0 }
    );

    sections.forEach(function (section) {
      observer.observe(section);
    });

    setActive(window.location.hash ? window.location.hash.slice(1) : sections[0].id);
  }

  /* --------------------------------------------------------- progress & to top */

  var ticking = false;

  function onScroll() {
    if (ticking) return;
    ticking = true;
    window.requestAnimationFrame(function () {
      var top = window.scrollY || document.documentElement.scrollTop;
      var height = document.documentElement.scrollHeight - window.innerHeight;
      var ratio = height > 0 ? Math.min(1, Math.max(0, top / height)) : 0;

      if (progress) progress.style.width = (ratio * 100).toFixed(2) + "%";

      if (toTop) toTop.classList.toggle("show", top > 600);

      if (!("IntersectionObserver" in window) && sections.length) {
        var current = sections[0].id;
        sections.forEach(function (section) {
          if (section.getBoundingClientRect().top <= (header ? header.offsetHeight : 0) + 90) {
            current = section.id;
          }
        });
        setActive(current);
      }

      ticking = false;
    });
  }

  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll);
  onScroll();

  if (toTop) {
    toTop.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: reduceMotion ? "auto" : "smooth" });
    });
  }

  /* ------------------------------------------------------------------ search */

  if (search && toc) {
    var groups = Array.prototype.slice.call(toc.querySelectorAll(".nav-group"));

    var normalize = function (value) {
      return value
        .toLowerCase()
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "");
    };

    var filter = function () {
      var query = normalize(search.value.trim());
      var shown = 0;

      groups.forEach(function (group) {
        var items = Array.prototype.slice.call(group.querySelectorAll("li"));
        var groupHas = false;

        items.forEach(function (item) {
          var link = item.querySelector("a");
          var section = link ? document.getElementById(link.getAttribute("href").slice(1)) : null;
          var haystack = normalize(
            (link ? link.textContent : "") + " " + (section ? section.textContent.slice(0, 260) : "")
          );
          var match = !query || haystack.indexOf(query) !== -1;
          item.hidden = !match;
          if (match) {
            groupHas = true;
            shown += 1;
          }
        });

        group.hidden = !groupHas;
      });

      if (navEmpty) navEmpty.style.display = shown === 0 && query ? "block" : "none";
    };

    search.addEventListener("input", filter);

    search.addEventListener("keydown", function (event) {
      if (event.key === "Escape") {
        search.value = "";
        filter();
        search.blur();
      }
    });
  }

  /* -------------------------------------------------------------- shortcuts */

  document.addEventListener("keydown", function (event) {
    var target = event.target;
    var typing =
      target &&
      (target.tagName === "INPUT" || target.tagName === "TEXTAREA" || target.isContentEditable);

    if (event.key === "/" && !typing && search) {
      event.preventDefault();
      if (window.innerWidth <= 880) setNav(true);
      search.focus();
    }

    if (event.key === "Escape" && body.classList.contains("nav-open")) {
      setNav(false);
    }
  });

  /* ------------------------------------------------------------ active on hash */

  window.addEventListener("hashchange", function () {
    if (window.location.hash) setActive(window.location.hash.slice(1));
  });
})();
