// ============================================================
// Module: src/scripts/reports.js
// Layer: Script
// Purpose: /reports-publications behaviour: the type / year dropdowns and title
//          search hide rows, and a hovered row turns coral or turquoise in
//          turn. Every row is in the HTML; nothing is fetched.
// Dependencies: none
// Called by: src/pages/reports-publications.astro
// Calls: filters-multi.js, report-filters.js, hero-letters.js
// ============================================================
import { hits, wire, wireSearch, fold } from './filters-multi.js';
import { typesFromUrl } from './report-filters.js';
import './hero-letters.js';

const rows = [...document.querySelectorAll('.rp-item')];
const empty = document.getElementById('rpEmpty');
const reset = document.getElementById('rpReset');
const DIMS = ['type', 'year'];
const state = { q: '', type: [], year: [] };
const titles = new Map(rows.map((row) => [row, fold(row.querySelector('.rp-title').textContent)]));

/** Does a row pass the search and every dropdown? */
const passes = (row) => titles.get(row).includes(state.q) && DIMS.every((key) => hits(row.dataset[key], state[key]));

const multi = wire('.rp .fv-filters .fv-filter:not(.ca-search)', state, apply);

function apply() {
  let shown = 0;
  rows.forEach((row) => {
    row.hidden = !passes(row);
    if (!row.hidden) shown += 1;
  });
  if (empty) empty.hidden = shown > 0;
  reset?.classList.toggle('is-live', !!state.q || multi.live());
}

const searchBox = wireSearch('.rp .fv-filters .ca-search', document.getElementById('rpSearch'), (_folded, raw) => {
  state.q = fold(raw);
  apply();
});

reset?.addEventListener('click', () => {
  state.q = '';
  searchBox.clear();
  multi.reset();
  apply();
});

const typeOptions = [...document.querySelectorAll('.fv-filter[data-key="type"] .fv-opt:not([data-val=""])')].map(
  (o) => ({ value: o.dataset.val, label: o.textContent.trim() }),
);
multi.set('type', typesFromUrl(location.search, typeOptions));
apply();

const COLOURS = ['#F76C53', '#19BAD1'];
let turn = 0;
document.querySelectorAll('.rp-link').forEach((link) => {
  link.addEventListener('mouseenter', () => {
    link.style.setProperty('--rp-hover', COLOURS[turn++ % 2]);
  });
});
