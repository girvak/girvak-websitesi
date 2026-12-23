/**
 * Module: tests/mailto.test.js
 * Layer: Test
 * Purpose: The address copied from a mailto: link.
 * Calls: src/scripts/mailto.js
 */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { addressFromMailto } from '../src/scripts/mailto.js';

test('plain address', () => {
  assert.equal(addressFromMailto('mailto:info@girvak.org'), 'info@girvak.org');
  assert.equal(addressFromMailto(' MAILTO:info@girvak.org '), 'info@girvak.org');
});

test('subject, body and fragment are dropped', () => {
  assert.equal(addressFromMailto('mailto:a@b.org?subject=Hi&body=x'), 'a@b.org');
  assert.equal(addressFromMailto('mailto:a@b.org#top'), 'a@b.org');
});

test('percent-encoding is decoded', () => {
  assert.equal(addressFromMailto('mailto:a%2Bb%40c.org'), 'a+b@c.org');
  assert.equal(addressFromMailto('mailto:%20a@c.org%20'), 'a@c.org');
});

test('a broken escape keeps the text as written', () => {
  assert.equal(addressFromMailto('mailto:100%@c.org'), '100%@c.org');
});

test('address given as ?to=', () => {
  assert.equal(addressFromMailto('mailto:?subject=x&to=a%40b.org'), 'a@b.org');
});

test('nothing to copy', () => {
  assert.equal(addressFromMailto('mailto:'), '');
  assert.equal(addressFromMailto('mailto:?subject=x'), '');
  assert.equal(addressFromMailto('https://girvak.org'), '');
  assert.equal(addressFromMailto(null), '');
});
