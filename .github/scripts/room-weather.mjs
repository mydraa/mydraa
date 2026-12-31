// The SVG is its own template. Lighting, weather and events use root attributes.
import { readFile, writeFile } from 'node:fs/promises';
import { pathToFileURL } from 'node:url';

const latitude = 43.6045;
const longitude = 1.444;
const zone = 'Europe/Paris';
const minute = 60_000;
const room = new URL('../../assets/room.svg', import.meta.url);

const endpoint = new URL('https://api.open-meteo.com/v1/forecast');
endpoint.search = new URLSearchParams({
  latitude, longitude, timezone: zone, forecast_days: 1, timeformat: 'unixtime',
  current: 'weather_code,precipitation,cloud_cover,wind_speed_10m,wind_gusts_10m',
  wind_speed_unit: 'kmh', daily: 'sunrise,sunset',
});

// Approximate local solar events in UTC during an outage. No machine time zone
// or fixed UTC offset is used. This is only used for the lighting, never for rain.
function estimatedSun(now) {
  const d = new Date(now);
  const day = Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate());
  const ordinal = 1 + (day - Date.UTC(d.getUTCFullYear(), 0, 1)) / 86400000;
  const rad = Math.PI / 180;
  const b = (ordinal - 81) * 2 * Math.PI / 364;
  const correction = 9.87 * Math.sin(2 * b) - 7.53 * Math.cos(b) - 1.5 * Math.sin(b);
  const noon = day + (720 - 4 * longitude - correction) * minute;
  const declination = 23.44 * rad * Math.sin(b);
  const lat = latitude * rad;
  const limit = (Math.sin(-0.833 * rad) - Math.sin(lat) * Math.sin(declination))
    / (Math.cos(lat) * Math.cos(declination));
  const halfDay = Math.acos(limit) / rad * 4 * minute;
  return [noon - halfDay, noon + halfDay];
}

export function lighting(now, daily) {
  let sunrise = daily?.sunrise?.[0] * 1000;
  let sunset = daily?.sunset?.[0] * 1000;
  if (!(sunrise < sunset && sunset - sunrise < 18 * 3600000
      && Math.abs(now - (sunset + sunrise) / 2) < 14 * 3600000)) {
    [sunrise, sunset] = estimatedSun(now);
  }
  if (now >= sunset - 75 * minute && now < sunset + 55 * minute) return 'dusk';
  return now >= sunrise && now < sunset ? 'day' : 'night';
}

export function conditions(current, now) {
  const { time, weather_code: code, precipitation, cloud_cover: cover,
          wind_speed_10m: wind, wind_gusts_10m: gust } = current ?? {};
  if (![time, code, precipitation, cover, wind, gust].every(Number.isFinite)
      || Math.abs(time * 1000 - now) > 90 * minute
      || cover < 0 || cover > 100 || code < 0 || code > 99
      || precipitation < 0 || wind < 0 || gust < 0) {
    throw new Error('Missing, invalid or stale weather data');
  }
  const snow = [71, 73, 75, 77, 85, 86].includes(code);
  const wet = !snow && (precipitation > 0 || (code >= 51 && code <= 67)
    || [80, 81, 82, 95, 96, 99].includes(code));
  const sky = wet || snow || cover >= 55 || [3, 45, 48].includes(code) ? 'cloudy' : 'clear';
  return [sky, snow ? 'snow' : wet ? 'wet' : '', wind >= 20 || gust >= 40 ? 'windy' : '']
    .filter(Boolean).join(' ');
}

export function occasion(now) {
  const local = new Intl.DateTimeFormat('en-GB', {
    timeZone: zone, day: '2-digit', month: '2-digit',
  }).formatToParts(now);
  const number = type => Number(local.find(part => part.type === type).value);
  const date = number('month') * 100 + number('day');
  if (date === 1231 || date === 101) return 'new-year';
  if (date >= 1201 && date <= 1226) return 'christmas';
  if (date >= 1025 && date <= 1031) return 'halloween';
  return 'none';
}

export function update(svg, data, now) {
  const attr = /^<svg class="(?:night|day|dusk) ((?:clear|cloudy)(?: wet| snow)?(?: windy)?)"/;
  const previous = svg.match(attr);
  if (!previous) throw new Error('Missing room state on the SVG root');
  const weather = data ? conditions(data.current, now) : previous[1];
  const state = lighting(now, data?.daily) + ' ' + weather;
  return svg.replace(attr, '<svg class="' + state + '"')
    .replace(/data-event="[^"]*"/, 'data-event="' + occasion(now) + '"');
}

async function refresh() {
  const original = await readFile(room, 'utf8');
  const now = Date.now();
  let next;
  for (let attempt = 1; attempt <= 2; attempt++) {
    try {
      const response = await fetch(endpoint, { signal: AbortSignal.timeout(10000) });
      if (!response.ok) throw new Error('Open-Meteo HTTP ' + response.status);
      const data = await response.json();
      if (!data?.current) throw new Error('Missing current conditions');
      next = update(original, data, now);
      console.log('Open-Meteo · Toulouse · ' + new Date(data.current.time * 1000).toISOString());
      break;
    } catch (error) {
      console.warn('Attempt ' + attempt + ': ' + error.message);
      if (attempt === 1) await new Promise(resolve => setTimeout(resolve, 2000));
    }
  }
  if (!next) {
    console.warn('::warning::Using previous weather and estimated solar times in Toulouse');
    next = update(original, null, now);
  }
  console.log(next.match(/^<svg class="([^"]+)"/)[1]);
  if (original !== next) await writeFile(room, next);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  await refresh();
}
