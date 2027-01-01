'use strict';

const { test } = require('node:test');
const assert = require('node:assert/strict');
const { calcDamage } = require('../src/calcEngine');

const archaludon = { species: 'Archaludon', ability: 'Stamina' };
const meowscarada = { species: 'Meowscarada', ability: 'Protean' };
const into = (types, move = 'Aura Sphere') => calcDamage(0, archaludon, { ...meowscarada, types }, move, {}).damage;
const from = (changes, move) => calcDamage(0, { ...meowscarada, ...changes }, archaludon, move, {}).damage;

// ADR-106. In a real game, Protean had made Meowscarada Electric: Aura Sphere did 44%, but the engine said 77.8-91.5%.
test('a changed type replaces both of its own types, also when only one is left', () => {
  const own = into(undefined)[0]; // Grass/Dark: super effective
  assert.ok(into(['Electric'])[0] < own * 0.55);
  assert.deepEqual(into(['Electric']), into(['Electric', '???']));
  assert.deepEqual(into(['Grass', 'Dark']), into(undefined));
  assert.ok(into(['???', 'Fighting'], 'Flash Cannon')[0] > 0); // Double Shock and Burn Up leave a typeless slot
});

test('an attacker uses its changed types, and Protean gives no bonus after it was used', () => {
  const electric = { types: ['Electric'], typeAbilityUsed: true };
  const none = { ability: 'Overgrow' };
  assert.ok(from({}, 'Triple Axel')[0] > from(none, 'Triple Axel')[0] * 1.3); // still available
  assert.deepEqual(from(electric, 'Triple Axel'), from({ ...none, types: ['Electric'] }, 'Triple Axel'));
  assert.ok(from(electric, 'Thunder Punch')[0] > from(none, 'Thunder Punch')[0] * 1.3); // its type now
  assert.ok(from(electric, 'Knock Off')[0] < from(none, 'Knock Off')[0] * 0.8); // no longer its type
});

test('unknown, three and misspelled types are refused, never guessed', () => {
  for (const types of [['unknown'], ['Water', 'Fire', 'Ghost'], ['Watr']]) {
    assert.throws(() => into(types), /Unsupported type change/);
  }
});
