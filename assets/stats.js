// Hover and keyboard-focus tooltips for the statistics charts. Every value is also
// printed on the page, so the tooltip only adds detail.
(() => {
  const marks = document.querySelectorAll("[data-tip-value]");
  if (!marks.length) return;
  const tip = document.createElement("div");
  tip.className = "chart-tip";
  tip.setAttribute("role", "tooltip");
  tip.hidden = true;
  document.body.append(tip);

  const place = (x, y) => {
    const { width, height } = tip.getBoundingClientRect();
    tip.style.left = `${Math.min(Math.max(8, x + 14), innerWidth - width - 8)}px`;
    tip.style.top = `${y - height - 12 < 8 ? y + 18 : y - height - 12}px`;
  };
  const show = (mark, x, y) => {
    const value = document.createElement("strong");
    value.textContent = mark.dataset.tipValue;
    const label = document.createElement("span");
    label.textContent = mark.dataset.tipLabel || "";
    tip.replaceChildren(value, label);
    tip.hidden = false;
    place(x, y);
  };
  const hide = () => { tip.hidden = true; };

  for (const mark of marks) {
    mark.addEventListener("pointermove", (e) => show(mark, e.clientX, e.clientY));
    mark.addEventListener("pointerleave", hide);
    mark.addEventListener("focus", () => {
      const r = mark.getBoundingClientRect();
      show(mark, r.left + Math.min(r.width / 2, 160), r.top);
    });
    mark.addEventListener("blur", hide);
  }
  addEventListener("keydown", (e) => { if (e.key === "Escape") hide(); });
  addEventListener("scroll", hide, { passive: true });
})();
