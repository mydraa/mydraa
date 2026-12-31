import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { lighting, conditions, update, occasion } from './room-weather.mjs';

const now = Date.parse('2026-12-31T12:00Z');
const current = { time: now / 1000, weather_code: 0, precipitation: 0,
  cloud_cover: 0, wind_speed_10m: 8, wind_gusts_10m: 16 };
const svg = readFileSync(new URL('../../assets/room.svg', import.meta.url), 'utf8');

test('local daylight, sunset and night from Unix timestamps regardless of runner timezone', () => {
  const daily = { sunrise: [(now - 4 * 3600000) / 1000], sunset: [(now + 5 * 3600000) / 1000] };
  const at = hours => lighting(now + hours * 3600000, daily);
  assert.deepEqual([-6,-4,0,4,5,6].map(at), ['night','day','day','dusk','dusk','night']);
});

test('outage fallback accounts for winter and summer', () => {
  assert.equal(lighting(Date.parse('2026-12-31T16:30Z')), 'dusk');
  assert.equal(lighting(Date.parse('2026-06-21T16:30Z')), 'day');
  assert.equal(lighting(Date.parse('2026-06-21T19:30Z')), 'dusk');
  assert.equal(lighting(Date.parse('2026-12-31T22:00Z')), 'night');
});

test('independent cloud, precipitation and wind flags', () => {
  const weather = changes => conditions({ ...current, ...changes }, now);
  assert.equal(weather({}), 'clear');
  assert.equal(weather({ cloud_cover: 60 }), 'cloudy');
  assert.equal(weather({ wind_speed_10m: 27 }), 'clear windy');
  assert.equal(weather({ weather_code: 61, wind_gusts_10m: 44 }), 'cloudy wet windy');
  assert.equal(weather({ precipitation: 0.1 }), 'cloudy wet');
  assert.equal(weather({ weather_code: 71, precipitation: 1 }), 'cloudy snow');
  assert.throws(() => weather({ time: 0 }));
  assert.throws(() => weather({ cloud_cover: null }));
});

test('only the state changes, repeated runs are stable, and failures preserve the last weather', () => {
  const data = {current: {...current, weather_code: 81, wind_speed_10m: 25}};
  const day = update(svg, data, now);
  assert.match(day, /^<svg class="day cloudy wet windy"/);
  assert.equal(update(day, data, now), day);
  const night = update(day, null, now + 10 * 3600000);
  assert.equal(night, day.replace('class="day ', 'class="night '));
  const withoutState = s => s.replace(/^<svg class="[^"]+" data-event="[^"]+"/, '<svg');
  assert.equal(withoutState(day), withoutState(svg));
  assert.throws(() => update('<svg/>', data, now));
});

test('decorations follow Paris time, even during a weather outage', () => {
  for (const [iso, expected] of [
    ['2026-10-24T21:59Z','none'], ['2026-10-24T22:00Z','halloween'],
    ['2026-10-31T23:00Z','none'], ['2026-11-30T23:00Z','christmas'],
    ['2026-12-26T23:00Z','none'], ['2026-12-30T23:00Z','new-year'],
    ['2027-01-01T22:59Z','new-year'], ['2027-01-01T23:00Z','none'],
  ]) {
    const time = Date.parse(iso);
    assert.equal(occasion(time), expected);
    const result = update(svg, null, time);
    assert.ok(result.includes('data-event="' + expected + '"'));
    assert.equal(update(result, null, time), result);
  }
});
