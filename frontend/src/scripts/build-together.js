// ============================================================
// Module: src/scripts/build-together.js
// Layer: Script
// Purpose: /build-together behaviour. One panel is open at a time: pointing at,
//          tapping or focusing another opens it instead. The headline's letters
//          change colour under the pointer (pp-heading.js) and the figures
//          count up when they scroll into view (count-up.js).
// Dependencies: none
// Called by: src/pages/build-together.astro
// Calls: src/scripts/home.js, pp-heading.js, count-up.js
// ============================================================
import './home.js';
import './pp-heading.js';
import './count-up.js';

const panels = [...document.querySelectorAll('.bts-p')];

/** @param {Element} panel The one to open. */
function open(panel) {
  panels.forEach((p) => {
    const on = p === panel;
    p.classList.toggle('is-on', on);
    p.querySelector('.bts-hit').setAttribute('aria-expanded', on ? 'true' : 'false');
  });
}

panels.forEach((panel) => {
  panel.addEventListener('mouseenter', () => open(panel));
  const hit = panel.querySelector('.bts-hit');
  hit.addEventListener('click', () => open(panel));
  hit.addEventListener('focus', () => open(panel));
});
