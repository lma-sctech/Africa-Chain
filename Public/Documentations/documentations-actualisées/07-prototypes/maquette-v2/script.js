(() => {
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];

  /* Toast */
  const toast = $("#toast");
  let toastTimer;
  const showToast = (msg) => {
    toast.textContent = msg;
    toast.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove("show"), 2800);
  };

  /* Menu mobile */
  const nav = $("#mainNav");
  const burger = $(".burger");
  const setNav = (open) => {
    nav.classList.toggle("open", open);
    document.body.classList.toggle("nav-open", open);
    burger.setAttribute("aria-expanded", String(open));
    if (open) $("a", nav).focus(); else burger.focus();
  };
  burger.addEventListener("click", () => setNav(true));
  $(".nav-close").addEventListener("click", () => setNav(false));
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && nav.classList.contains("open")) setNav(false); });
  document.addEventListener("click", (e) => {
    if (nav.classList.contains("open") && !nav.contains(e.target) && !burger.contains(e.target)) setNav(false);
  });

  /* Recherche */
  const q = $("#q");
  $("[data-focus-search]").addEventListener("click", () => { q.focus(); q.scrollIntoView({ block: "center", behavior: "smooth" }); });
  $("#searchForm").addEventListener("submit", (e) => {
    e.preventDefault();
    const term = q.value.trim();
    showToast(term ? `Recherche « ${term} » — à relier au moteur du site` : "Saisissez une actualité, un pays ou un service");
    if (!term) q.focus();
  });

  /* Tags rapides : bascule et pré-remplissage de la recherche */
  $$(".quick-tags button").forEach((btn) => {
    btn.addEventListener("click", () => {
      const on = btn.getAttribute("aria-pressed") !== "true";
      $$(".quick-tags button").forEach((b) => b.setAttribute("aria-pressed", "false"));
      btn.setAttribute("aria-pressed", String(on));
      q.value = on ? btn.textContent : "";
    });
  });

  /* Carrousel « À la une » */
  const slides = [
    { img: "assets/tanger-med.jpg", pos: "center", alt: "Port de Tanger Med illuminé au crépuscule", cat: "Infrastructures", title: "Tanger Med : un hub stratégique pour l’Afrique et l’Europe", date: "2025-11-12", label: "12 Nov 2025", read: "5 min de lecture" },
    { img: "assets/hero.jpg", pos: "62% 78%", alt: "Porte-conteneurs et camion sur un terminal portuaire", cat: "Transport", title: "Corridors multimodaux : le port et la route enfin connectés", date: "2025-11-07", label: "07 Nov 2025", read: "4 min de lecture" },
    { img: "assets/africa-map.jpg", pos: "center", alt: "Carte lumineuse de l’Afrique", cat: "Commerce", title: "ZLECAf : quels gains pour les chargeurs africains en 2026 ?", date: "2025-11-05", label: "05 Nov 2025", read: "6 min de lecture" },
    { img: "assets/hero.jpg", pos: "100% 70%", alt: "Conteneurs empilés sur un quai", cat: "Logistique", title: "Conteneurs : la course aux capacités dans les ports d’Afrique de l’Ouest", date: "2025-11-03", label: "03 Nov 2025", read: "3 min de lecture" },
  ];
  const img = $("#featImg"), tabs = $$(".featured .dots button");
  let current = 0, timer;
  const show = (i) => {
    current = (i + slides.length) % slides.length;
    const s = slides[current];
    img.style.opacity = 0;
    setTimeout(() => {
      img.src = s.img; img.alt = s.alt; img.style.objectPosition = s.pos;
      img.style.opacity = 1;
    }, 180);
    $("#featCat").textContent = s.cat;
    $("#featTitle").textContent = s.title;
    const d = $("#featDate"); d.dateTime = s.date; d.textContent = s.label;
    $("#featRead").textContent = s.read;
    tabs.forEach((t, k) => t.setAttribute("aria-selected", String(k === current)));
  };
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const restart = () => { clearInterval(timer); if (!reduced) timer = setInterval(() => show(current + 1), 7000); };
  $(".featured .prev").addEventListener("click", () => { show(current - 1); restart(); });
  $(".featured .next").addEventListener("click", () => { show(current + 1); restart(); });
  tabs.forEach((t, k) => t.addEventListener("click", () => { show(k); restart(); }));
  const featured = $(".featured");
  featured.addEventListener("mouseenter", () => clearInterval(timer));
  featured.addEventListener("mouseleave", restart);
  featured.addEventListener("focusin", () => clearInterval(timer));
  restart();

  /* Newsletter */
  const email = $("#nl-email");
  $("#newsletterForm").addEventListener("submit", (e) => {
    e.preventDefault();
    if (!email.checkValidity() || !email.value) {
      email.setAttribute("aria-invalid", "true");
      showToast("Merci de saisir une adresse email valide");
      email.focus();
      return;
    }
    email.removeAttribute("aria-invalid");
    showToast("Inscription enregistrée (démo) — à relier à l’outil d’emailing");
    e.currentTarget.reset();
  });
  email.addEventListener("input", () => email.removeAttribute("aria-invalid"));

  /* Notifications */
  $(".bell").addEventListener("click", (e) => {
    const badge = $(".badge", e.currentTarget);
    if (badge) { badge.remove(); e.currentTarget.setAttribute("aria-label", "Notifications"); }
    showToast("3 nouvelles alertes : appels d’offres, douanes, événements");
  });

  /* Liens de démonstration */
  $$('a[href="#"]').forEach((a) => a.addEventListener("click", (e) => {
    e.preventDefault();
    if (nav.classList.contains("open")) setNav(false);
  }));
})();
