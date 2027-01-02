'use strict';

const { test } = require('node:test');
const assert = require('node:assert/strict');
const { Dex } = require('@pkmn/dex');
const { calcDamage, compareSpeed, formeAbility } = require('../src/calcEngine');

const attacker = { species: 'Garchomp' };
const defender = { species: 'Incineroar' };

test('every Z and Max move is refused at the engine boundary', () => {
  const moves = Dex.moves.all().filter(move => move.isZ || move.isMax);
  assert.ok(moves.length > 50);
  for (const move of moves) {
    assert.throws(() => calcDamage(0, attacker, defender, move.name), /Unsupported battle mechanic/);
  }
});

test('foreign set fields, crystals and formes are refused even through direct IPC payloads', () => {
  for (const entry of [
    { teraType: 'Steel' }, { isDynamaxed: true }, { useZ: true },
    { item: 'Groundium Z' }, { battleForme: 'Charizard-Gmax' },
    { species: 'Groudon-Primal' },
  ]) {
    assert.throws(() => calcDamage(0, { ...attacker, ...entry }, defender, 'Dragon Claw'),
      /Only Mega Evolution/);
  }
});

test('missing Champions support never changes damage or speed rules to another game', () => {
  const missing = { species: 'Amoonguss' };
  assert.throws(() => calcDamage(0, attacker, missing, 'Dragon Claw'), /Champions engine/);
  assert.throws(() => compareSpeed(0, attacker, missing), /Champions engine/);
});

test('Mega Evolution remains supported under Champions rules', () => {
  const result = calcDamage(0, { species: 'Charizard', battleForme: 'Charizard-Mega-Y' },
    defender, 'Flamethrower');
  assert.ok(result.maxPercent > 0);
  assert.match(result.desc, /Mega/);
});

test('an item or ability the calculator lacks is refused, never ignored', () => {
  assert.throws(() => calcDamage(0, { ...attacker, item: 'Booster Energy' }, defender, 'Dragon Claw'), /Champions engine: Booster Energy/);
  assert.throws(() => calcDamage(0, attacker, { ...defender, item: 'rockyhelmetx' }, 'Dragon Claw'), /rockyhelmetx/);
  assert.throws(() => calcDamage(0, attacker, { ...defender, ability: 'Protosynthesis' }, 'Dragon Claw'), /Protosynthesis/);
  for (const entry of [{}, { item: '' }, { item: null, ability: null }, { item: 'lifeorb', ability: 'Rough Skin' }]) {
    assert.ok(calcDamage(0, { ...attacker, ...entry }, defender, 'Dragon Claw').maxPercent > 0);
  }
});

test('Reg M-D Pokemon, moves and items have their own damage', () => {
  const plain = calcDamage(0, attacker, defender, 'Earthquake').maxPercent;
  const band = calcDamage(0, { ...attacker, item: 'Choice Band' }, defender, 'Earthquake').maxPercent;
  assert.ok(Math.abs(band / plain - 1.5) < 0.03, `${band} / ${plain}`);
  const voice = (item) => calcDamage(0, { species: 'Sylveon' }, { ...attacker, item }, 'Hyper Voice').maxPercent;
  assert.ok(Math.abs(voice('Assault Vest') / voice('') - 2 / 3) < 0.03);
  for (const [species, move] of [['Regidrago', 'Dragon Energy'], ['Regieleki', 'Thunder Cage'], ['Heatran', 'Magma Storm'],
    ['Latias-Mega', 'Mist Ball'], ['Heatran-Mega', 'Heat Wave'], ['Dondozo', 'Order Up']]) {
    assert.ok(calcDamage(0, { species }, { species: 'Milotic' }, move).maxPercent > 0, species);
  }
});

test('a boost the log already shows is not added again by its ability', () => {
  const pulse = (ability, boosts) => calcDamage(0, { species: 'Tatsugiri-Curly-Mega', ability, boosts }, { species: 'Milotic' }, 'Draco Meteor').damage;
  assert.deepEqual(pulse('Special Order', { spa: 1 }), calcDamage(0, { species: 'Tatsugiri', ability: 'Storm Drain', boosts: { spa: 1 },
    battleForme: 'Tatsugiri-Curly-Mega' }, { species: 'Milotic' }, 'Draco Meteor').damage);
  assert.notDeepEqual(pulse('Special Order', { spa: 1 }), pulse('Special Order', {}));
  const own = pulse('Special Order', {}), boosted = pulse('Special Order', { spa: 1 });
  assert.ok(Math.abs(boosted[15] / own[15] - 1.5) < 0.05);  // a hidden +1 would make this 1.33
  assert.equal(formeAbility(0, 'Tatsugiri-Curly-Mega'), 'Special Order');
});

test('Slow Start halves Attack and Speed only while it is active', () => {
  const giga = { species: 'Regigigas', ability: 'Slow Start' };
  const hit = (on) => calcDamage(0, { ...giga, slowStart: on }, defender, 'Body Slam').maxPercent;
  assert.ok(Math.abs(hit(true) / hit(false) - 0.5) < 0.03);
  const speed = (on) => compareSpeed(0, { ...giga, slowStart: on }, defender).attackerSpeed;
  assert.equal(speed(true), Math.floor(speed(false) / 2));
});
