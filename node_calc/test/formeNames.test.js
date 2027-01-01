'use strict';

const { test } = require('node:test');
const assert = require('node:assert/strict');
const { calcDamage, compareSpeed } = require('../src/calcEngine');

const foe = { species: 'Incineroar', nature: 'Hardy' };
const hit = (attacker, defender, move) => calcDamage(0, attacker, defender, move);

test('plain Aegislash attacks with Blade stats and is hit with Shield stats (ADR-155)', () => {
  const plain = { species: 'Aegislash', nature: 'Hardy' };
  assert.equal(hit(plain, foe, 'Shadow Ball').maxPercent,
    hit({ ...plain, species: 'Aegislash-Blade' }, foe, 'Shadow Ball').maxPercent);
  assert.equal(hit(foe, plain, 'Flare Blitz').maxPercent,
    hit(foe, { ...plain, species: 'Aegislash-Shield' }, 'Flare Blitz').maxPercent);
  assert.ok(compareSpeed(0, plain, foe).attackerSpeed > 0);
});

test('Aegislash seen in Blade forme is hit with Blade stats', () => {
  const blade = { species: 'Aegislash', battleForme: 'Aegislash-Blade' };
  assert.ok(hit(foe, blade, 'Flare Blitz').maxPercent > hit(foe, { species: 'Aegislash' }, 'Flare Blitz').maxPercent);
});

test('a description never shows the engine-only name of Aegislash', () => {
  assert.doesNotMatch(hit({ species: 'Aegislash' }, foe, 'Shadow Ball').desc, /Both/);
});

test('a cosmetic forme uses its base species', () => {
  for (const [forme, base] of [['Vivillon-Garden', 'Vivillon'], ['Florges-White', 'Florges'], ['Alcremie-Matcha-Cream', 'Alcremie']]) {
    assert.equal(hit(foe, { species: forme }, 'Flare Blitz').maxPercent, hit(foe, { species: base }, 'Flare Blitz').maxPercent);
  }
});
