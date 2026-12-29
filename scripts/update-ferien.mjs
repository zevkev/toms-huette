// Holt die Schulferien NRW automatisch und schreibt js/ferien-data.js.
// Läuft bei jeder Veröffentlichung und einmal im Monat (siehe .github/workflows/deploy.yml).
import { readFile, writeFile } from 'node:fs/promises';

const FILE = new URL('../js/ferien-data.js', import.meta.url);
const API = 'https://openholidaysapi.org/SchoolHolidays?countryIsoCode=DE&subdivisionCode=DE-NW&languageIsoCode=DE';

const year = new Date().getFullYear();
// Die Schnittstelle erlaubt höchstens drei Jahre pro Abfrage
const ranges = [[`${year - 1}-12-01`, `${year + 1}-12-31`], [`${year + 2}-01-01`, `${year + 4}-12-31`]];

try {
  const found = new Map();
  for (const [from, to] of ranges) {
    const res = await fetch(`${API}&validFrom=${from}&validTo=${to}`, { signal: AbortSignal.timeout(20000) });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    for (const h of await res.json()) {
      const name = h.name.find((n) => n.language === 'DE')?.text;
      if (!name || ![h.startDate, h.endDate].every((d) => /^\d{4}-\d{2}-\d{2}$/.test(d))) throw new Error('Unerwartete Daten');
      found.set(h.startDate, { name: `${name} NRW`, from: h.startDate, to: h.endDate });
    }
  }
  const list = [...found.values()].sort((a, b) => a.from.localeCompare(b.from));
  const old = await readFile(FILE, 'utf8').catch(() => '');
  const oldEnd = [...old.matchAll(/to: '([\d-]+)'/g)].map((m) => m[1]).sort().at(-1) || '';
  if (list.length < 5 || list.at(-1).to < oldEnd) throw new Error('Die neuen Daten reichen weniger weit als die vorhandenen');
  const rows = list.map((h) => `  { name: '${h.name}', from: '${h.from}', to: '${h.to}' },`).join('\n');
  await writeFile(FILE, `// Automatisch erzeugt von scripts/update-ferien.mjs, bitte nicht von Hand ändern.\nexport const FERIEN_DATA = [\n${rows}\n];\n`);
  console.log(`Ferien NRW aktualisiert: ${list.length} Einträge bis ${list.at(-1).to}`);
} catch (err) {
  console.log(`::warning::Ferien nicht aktualisiert, die vorhandenen Daten bleiben: ${err.message}`);
}
