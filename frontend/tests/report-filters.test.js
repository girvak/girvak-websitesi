// Module: tests/report-filters.test.js
// Layer: Test
// Purpose: The reports page's `?type=` preselection.
// Dependencies: node:test
// Called by: npm test
// Calls: src/scripts/report-filters.js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { typesFromUrl } from '../src/scripts/report-filters.js';

const options = [{ value: 'impact', label: 'impact' }, { value: 'annual', label: 'activity report' }];

test('?type= takes a value or a label, in any case, and drops unknown names', () => {
  assert.deepEqual(typesFromUrl('?type=Impact', options), ['impact']);
  assert.deepEqual(typesFromUrl('?type=activity%20report&type=nope', options), ['annual']);
  assert.deepEqual(typesFromUrl('', options), []);
});
