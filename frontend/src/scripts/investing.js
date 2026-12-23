// ============================================================
// Module: src/scripts/investing.js
// Layer: Script
// Purpose: /investing behaviour. The headline's letters change colour under the
//          pointer (pp-heading.js), the mosaic's numbers count up (count-up.js),
//          and the links at the foot alternate turquoise and coral on each hover.
// Dependencies: none
// Called by: src/pages/investing.astro
// Calls: src/scripts/home.js, pp-heading.js, count-up.js
// ============================================================
import './home.js';
import './pp-heading.js';
import './count-up.js';

const COLOURS = ['#19BAD1', '#F76C53'];
let turn = 0;
document.querySelectorAll('.iv-link').forEach((link) => {
  link.addEventListener('mouseenter', () => {
    link.style.setProperty('--iv-hover', COLOURS[turn++ % 2]);
  });
});
