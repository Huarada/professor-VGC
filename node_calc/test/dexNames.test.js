'use strict';

const { test } = require('node:test');
const assert = require('node:assert/strict');
const { dexNames } = require('../src/calcEngine');

// ADR-105: an item the engine does not have would change nothing without any error, so its name is checked first.
test('Champions has its own item list, and unknown name kinds are refused', () => {
  const champions = dexNames(0, 'items');
  for (const item of ['Focus Sash', 'Life Orb', 'Choice Scarf']) assert.ok(champions.includes(item), item);
  for (const item of ['Booster Energy', 'Heavy-Duty Boots']) {
    assert.ok(!champions.includes(item), item);
    assert.ok(dexNames(9, 'items').includes(item), item);
  }
  assert.ok(dexNames(0, 'abilities').includes('Protean'));
  assert.throws(() => dexNames(0, 'moves'), /Unknown name kind/);
});
