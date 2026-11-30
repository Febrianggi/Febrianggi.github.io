// Plain .txt content loader and "KEY: value" parser.
//
// Format rules (see also README.md):
//   KEY: value               -> uppercase key (A-Z, 0-9, _) at the start of a line
//   continuation line        -> appends to the previous key's value
//   (blank line)             -> separates paragraphs
//   - item                   -> if all non-empty lines start with "- ", parsed as a list
//   ---                      -> separates records in multi-entry files
//   # comment                -> ignored

const KEY_LINE = /^([A-Z][A-Z0-9_]*):[ \t]?(.*)$/;

export function parse(text) {
  const records = [];
  let record = {};
  let key = null;

  const flush = () => {
    if (Object.keys(record).length) records.push(finalize(record));
    record = {};
    key = null;
  };

  for (const raw of text.replace(/\r\n?/g, "\n").split("\n")) {
    const line = raw.replace(/\s+$/, "");
    if (/^\s*#/.test(line)) continue;
    if (/^-{3,}$/.test(line.trim())) { flush(); continue; }
    const match = line.match(KEY_LINE);
    if (match) {
      key = match[1];
      record[key] = match[2] ? [match[2]] : [];
      continue;
    }
    if (key) record[key].push(line.trim());
  }
  flush();
  return records;
}

function finalize(record) {
  const out = {};
  for (const [key, lines] of Object.entries(record)) {
    while (lines.length && !lines[0]) lines.shift();
    while (lines.length && !lines[lines.length - 1]) lines.pop();
    const filled = lines.filter(Boolean);
    if (filled.length && filled.every(l => l.startsWith("- "))) {
      out[key] = filled.map(l => l.slice(2).trim());
    } else {
      // Join wrapped lines into paragraphs; blank lines start a new paragraph.
      out[key] = lines.join("\n").split(/\n{2,}/).map(p => p.replace(/\n/g, " ").trim()).filter(Boolean).join("\n\n");
    }
  }
  return out;
}

export class ContentError extends Error {
  constructor(file, status) {
    super(`${file} (${status})`);
    this.file = file;
    this.status = status;
  }
}

async function fetchText(path) {
  let response;
  try {
    response = await fetch(path, { cache: "no-cache" });
  } catch {
    throw new ContentError(path, "network");
  }
  if (!response.ok) throw new ContentError(path, response.status);
  return response.text();
}

const cache = new Map();

/** Load a content file. `file` is relative to content/en/ (or content/ when shared is true). */
export async function load(file, { shared = false } = {}) {
  const id = `${shared}:${file}`;
  if (cache.has(id)) return cache.get(id);

  const promise = (async () => parse(await fetchText(shared ? `content/${file}` : `content/en/${file}`)))();

  cache.set(id, promise);
  promise.catch(() => cache.delete(id));
  return promise;
}

/** Convert "a, b, c" into ["a", "b", "c"]. */
export const splitList = value => (Array.isArray(value) ? value : (value || "").split(","))
  .map(s => s.trim()).filter(Boolean);

/** Convert "path | alt" entries into [{ src, alt }]. */
export const parseImages = value => (Array.isArray(value) ? value : (value ? [value] : []))
  .map(item => {
    const [src, ...alt] = item.split("|");
    return { src: src.trim(), alt: alt.join("|").trim() };
  })
  .filter(img => img.src);
