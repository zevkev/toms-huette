// Feiertage (Niedersachsen, dort liegt Borkum) und Schulferien NRW für die Kalender-Hinweise.
import { toISO, addDays } from './pricing.js';
import { FERIEN_DATA } from './ferien-data.js';

// Schulferien NRW, werden automatisch aktualisiert (scripts/update-ferien.mjs)
export const FERIEN = [...FERIEN_DATA];

// Reserve: Reichen die mitgelieferten Daten kein Jahr mehr voraus, direkt bei der Ferien-Schnittstelle nachladen.
// Liefert true, wenn neue Ferien dazugekommen sind.
export async function ensureFerien() {
  const today = new Date();
  const until = toISO(addDays(today, 400));
  if (FERIEN.some((f) => f.to >= until)) return false;
  try {
    const res = await fetch(`https://openholidaysapi.org/SchoolHolidays?countryIsoCode=DE&subdivisionCode=DE-NW&languageIsoCode=DE&validFrom=${toISO(today)}&validTo=${toISO(addDays(today, 1000))}`);
    const list = (await res.json()).map((h) => ({ name: `${h.name[0].text} NRW`, from: h.startDate, to: h.endDate }));
    const neu = list.filter((h) => !FERIEN.some((f) => f.from === h.from));
    FERIEN.push(...neu);
    return neu.length > 0;
  } catch {
    return false;
  }
}

// Ostersonntag nach der Gaußschen Osterformel (Anonymer gregorianischer Algorithmus)
function easter(year) {
  const a = year % 19;
  const b = Math.floor(year / 100);
  const c = year % 100;
  const d = Math.floor(b / 4);
  const e = b % 4;
  const f = Math.floor((b + 8) / 25);
  const g = Math.floor((b - f + 1) / 3);
  const h = (19 * a + b - d - g + 15) % 30;
  const i = Math.floor(c / 4);
  const k = c % 4;
  const l = (32 + 2 * e + 2 * i - h - k) % 7;
  const m = Math.floor((a + 11 * h + 22 * l) / 451);
  const month = Math.floor((h + l - 7 * m + 114) / 31);
  const day = ((h + l - 7 * m + 114) % 31) + 1;
  return new Date(year, month - 1, day);
}

const cache = new Map();
function holidaysOf(year) {
  if (cache.has(year)) return cache.get(year);
  const e = easter(year);
  const list = {
    [`${year}-01-01`]: 'Neujahr',
    [toISO(addDays(e, -2))]: 'Karfreitag',
    [toISO(e)]: 'Ostersonntag',
    [toISO(addDays(e, 1))]: 'Ostermontag',
    [`${year}-05-01`]: 'Tag der Arbeit',
    [toISO(addDays(e, 39))]: 'Christi Himmelfahrt',
    [toISO(addDays(e, 49))]: 'Pfingstsonntag',
    [toISO(addDays(e, 50))]: 'Pfingstmontag',
    [`${year}-10-03`]: 'Tag der Deutschen Einheit',
    [`${year}-10-31`]: 'Reformationstag',
    [`${year}-12-24`]: 'Heiligabend',
    [`${year}-12-25`]: '1. Weihnachtstag',
    [`${year}-12-26`]: '2. Weihnachtstag',
    [`${year}-12-31`]: 'Silvester',
  };
  cache.set(year, list);
  return list;
}

export const holidayFor = (iso) => holidaysOf(Number(iso.slice(0, 4)))[iso] || null;
export const ferienFor = (iso) => FERIEN.find((f) => f.from <= iso && iso <= f.to) || null;
