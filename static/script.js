document.documentElement.classList.add("js");

// Mobile menu
const menuBtn = document.getElementById("menu-btn");
menuBtn.addEventListener("click", () => {
  const open = document.getElementById("nav").classList.toggle("open");
  menuBtn.setAttribute("aria-expanded", open);
});

// Course search
const search = document.getElementById("search");
if (search) {
  search.addEventListener("input", () => {
    const query = search.value.toLowerCase();
    document.querySelectorAll(".course").forEach(card => {
      card.hidden = !card.textContent.toLowerCase().includes(query);
    });
  });
}

// Print report
const printBtn = document.getElementById("print-btn");
if (printBtn) printBtn.addEventListener("click", () => window.print());