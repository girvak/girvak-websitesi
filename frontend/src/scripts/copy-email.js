// ============================================================
// Module: src/scripts/copy-email.js
// Layer: Script
// Purpose: Clicking any mailto: link, on any page, copies the address instead of
//          opening the mail app, and says so in a short notification. One
//          delegated listener, so links added later or written by editors work
//          too. The href stays: without this script the link behaves as usual.
// Dependencies: none
// Called by: src/layouts/BaseLayout.astro
// Calls: src/scripts/mailto.js
// ============================================================
import { addressFromMailto } from './mailto.js';

const COPIED_MS = 2400;
/** Longer when the visitor has to copy the address by hand. */
const MANUAL_MS = 8000;
const FADE_MS = 300;

// In the page from the start: screen readers only announce changes to a live
// region that already exists.
const toast = document.createElement('div');
toast.className = 'toast';
toast.setAttribute('role', 'status');
toast.setAttribute('aria-live', 'polite');
document.body.appendChild(toast);

let showTimer = 0;
let hideTimer = 0;

/**
 * @param {string} message
 * @param {boolean} manual The address is in the message, to be selected by hand.
 */
function notify(message, manual) {
  clearTimeout(showTimer);
  clearTimeout(hideTimer);
  // Emptied first, so the same message is announced again on a second click.
  toast.textContent = '';
  showTimer = window.setTimeout(() => {
    toast.textContent = message;
    toast.classList.toggle('is-manual', manual);
    toast.classList.add('is-on');
    hideTimer = window.setTimeout(() => {
      toast.classList.remove('is-on', 'is-manual');
      hideTimer = window.setTimeout(() => { toast.textContent = ''; }, FADE_MS);
    }, manual ? MANUAL_MS : COPIED_MS);
  }, 50);
}

/**
 * The clipboard API, or the older select-and-copy where that is missing
 * (plain http) or refused.
 * @param {string} text
 * @returns {Promise<boolean>} Whether the text really is on the clipboard.
 */
async function copy(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    const focused = document.activeElement;
    const field = document.createElement('textarea');
    field.value = text;
    field.readOnly = true;
    field.className = 'toast-copy-field';
    document.body.appendChild(field);
    field.select();
    let done = false;
    try { done = document.execCommand('copy'); } catch { done = false; }
    field.remove();
    if (focused instanceof HTMLElement) focused.focus({ preventScroll: true });
    return done;
  }
}

/** @param {MouseEvent} e */
async function onClick(e) {
  // `click` is the primary button and the keyboard; `auxclick` adds the middle
  // button. The right button keeps its context menu.
  if (e.type === 'auxclick' && e.button !== 1) return;
  if (!(e.target instanceof Element)) return;
  const link = e.target.closest('a[href^="mailto:" i]');
  const address = addressFromMailto(link?.getAttribute('href'));
  if (!address) return;
  e.preventDefault();
  if (await copy(address)) notify('Copied to clipboard', false);
  else notify(`Couldn't copy. Email: ${address}`, true);
}

// Capture: nothing on the way down can stop the click before it is seen here.
document.addEventListener('click', onClick, true);
document.addEventListener('auxclick', onClick, true);
