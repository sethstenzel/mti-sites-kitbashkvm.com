// Small-screen menu. Without JavaScript the menu is simply always open.
const masthead = document.getElementById("masthead");
const toggle = masthead.querySelector(".menu-toggle");
toggle.hidden = false;
masthead.classList.add("collapsible");
toggle.addEventListener("click", () => {
  const open = masthead.classList.toggle("open");
  toggle.setAttribute("aria-expanded", open);
});

// Back to top, once the page has been scrolled.
const scrollUp = document.querySelector(".scroll-up");
addEventListener("scroll", () => { scrollUp.hidden = scrollY < 1000; }, { passive: true });
