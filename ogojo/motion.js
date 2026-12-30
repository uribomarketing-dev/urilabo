"use strict";
(() => {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        entry.target.classList.add("maison-reveal");
        observer.unobserve(entry.target);
      }
    }, {threshold: 0.12});
    document.querySelectorAll(".statement-chapter, .statement-material-copy, .statement-closing h3, .intro-copy, .section-heading, .edition-copy, .style-grid article, .order-layout").forEach(el => observer.observe(el));
  }
  document.addEventListener("click", event => {
    if (!(event.target instanceof Element)) return;
    const button = event.target.closest("[data-idx], [data-bag], [data-use]");
    if (!button || button.disabled) return;
    const targets = button.matches("[data-idx]") ? ["charmPhoto","colorName","colorJa","bonusHanging"] : button.matches("[data-bag]") ? ["bagPanel"] : ["useVisual"];
    for (const id of targets) {
      const el=document.getElementById(id);
      if (!el) continue;
      el.classList.remove("maison-detail");
      void el.offsetWidth;
      el.classList.add("maison-detail");
    }
  });
})();
