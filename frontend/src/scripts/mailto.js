// ============================================================
// Module: src/scripts/mailto.js
// Layer: Script
// Purpose: The address inside a mailto: href. Pure; it touches no DOM.
// Dependencies: none
// Called by: src/scripts/copy-email.js, tests/mailto.test.js
// Calls: none
// ============================================================

/**
 * The address(es) a mailto: link writes to, without ?subject= and the like,
 * percent-decoded. A link with no address in its path may carry it in `?to=`.
 * @param {string | null | undefined} href The link's `href` attribute.
 * @returns {string} Empty when this is not a mailto: link or it names nobody.
 */
export function addressFromMailto(href) {
  const match = /^\s*mailto:([^?#]*)(\?[^#]*)?/i.exec(href ?? '');
  if (!match) return '';
  const [, path, query = ''] = match;
  const to = /[?&]to=([^&]*)/i.exec(query)?.[1] ?? '';
  const raw = path.trim() || to;
  try {
    return decodeURIComponent(raw).trim();
  } catch {
    // A stray % an editor typed: the text as written is the best there is.
    return raw.trim();
  }
}
