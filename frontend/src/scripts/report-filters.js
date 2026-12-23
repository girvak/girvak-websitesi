// ============================================================
// Module: src/scripts/report-filters.js
// Layer: Lib
// Purpose: The reports page's matching rules, DOM-free and tested
//          (tests/report-filters.test.js).
// Dependencies: none
// Called by: src/scripts/reports.js
// Calls: none
// ============================================================

/**
 * `?type=` may name a type by its value or its label, in any case. Types are
 * English words, so not the Turkish casing: there `Impact` becomes `ımpact`.
 * @param {string} search  `location.search`.
 * @param {{ value: string, label: string }[]} options
 * @returns {string[]} The values of the options named; unknown names are dropped.
 */
export function typesFromUrl(search, options) {
  const wanted = new URLSearchParams(search).getAll('type').map((v) => v.toLowerCase());
  return options.filter((o) => wanted.includes(o.value.toLowerCase()) || wanted.includes(o.label.toLowerCase())).map((o) => o.value);
}
