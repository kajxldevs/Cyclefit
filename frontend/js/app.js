// ---------------------------------------------------------------
// CycleFit - shared front-end helpers
// Point this at wherever api.py is actually running/deployed.
// ---------------------------------------------------------------
const API_BASE = window.CYCLEFIT_API_BASE || "http://127.0.0.1:8000";

function currentUsername() {
  return localStorage.getItem("cf_username") || "";
}

function requireLogin(redirectTo = "login.html") {
  if (!currentUsername()) {
    window.location.href = redirectTo;
  }
}

async function api(path, { method = "GET", body } = {}) {
  const url = `${API_BASE}${path}`;
  const res = await fetch(url, {
    method,
    headers: body ? { "Content-Type": "application/json" } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!res.ok) throw new Error(`Request failed: ${res.status}`);
  return res.json();
}

// Swap a skeleton element for real content once data is ready.
// Usage: swapSkeleton('workout-skel', 'workout-content')
function swapSkeleton(skeletonId, contentId) {
  const skel = document.getElementById(skeletonId);
  const content = document.getElementById(contentId);
  if (skel) skel.style.display = "none";
  if (content) content.style.display = "block";
}

// ---------------- Mobile nav ----------------
document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.querySelector(".nav-toggle");
  const links = document.querySelector(".nav-links");
  if (toggle && links) {
    toggle.addEventListener("click", () => {
      const open = links.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  // ---------------- Cookie consent ----------------
  const banner = document.getElementById("cookie-banner");
  if (banner) {
    if (!localStorage.getItem("cf_cookie_consent")) {
      requestAnimationFrame(() => banner.classList.add("show"));
    }
    const accept = document.getElementById("cookie-accept");
    const decline = document.getElementById("cookie-decline");
    const hide = () => {
      banner.classList.remove("show");
      setTimeout(() => (banner.style.display = "none"), 300);
    };
    if (accept) accept.addEventListener("click", () => { localStorage.setItem("cf_cookie_consent", "accepted"); hide(); });
    if (decline) decline.addEventListener("click", () => { localStorage.setItem("cf_cookie_consent", "declined"); hide(); });
  }

  // ---------------- Nav active state ----------------
  const current = window.location.pathname.split("/").pop() || "index.html";
  document.querySelectorAll(".nav-links a[data-page]").forEach((a) => {
    if (a.dataset.page === current) a.classList.add("active");
  });
});
