/**
 * Office Script: Fill CR template
 *
 * Fills the {{placeholders}} in a Word template and returns the finished .docx.
 * Power Automate calls it with Excel Online (Business) › Run script, a standard
 * (non-Premium) action. See CR-Form-Flow-Guide.md.
 *
 * Inputs
 *   templateBase64  the template .docx, as base64 (Get file content › $content)
 *   valuesJson      {"CRNumber": "CR-2026-005", "chkHardware": true, ...}
 *
 * Output
 *   the filled .docx, as base64 (Create file / Add attachment with base64ToBinary)
 *
 * Placeholder rules
 *   {{Name}}     replaced with values.Name; line breaks are kept; missing → blank
 *   {{chkName}}  ☒ when values.chkName is true (or "true", "Yes", 1), otherwise ☐
 *   {{List.Field}}  in a table row: the row is repeated once per item of
 *                values.List, a JSON array as text, e.g.
 *                "Scope": "[{\"Item\": \"Cisco 9300\", \"Baseline\": \"IOS 17.3\"}]".
 *                {{List.No}} numbers the rows. No items → one blank row.
 *   A placeholder Word has split across formatting runs still works.
 */
function main(workbook: ExcelScript.Workbook, templateBase64: string, valuesJson: string): string {
  const values = JSON.parse(valuesJson) as { [key: string]: string | number | boolean | null };
  const files = readZip(base64ToBytes(templateBase64));

  for (const f of files) {
    if (/^word\/(document|header\d*|footer\d*)\.xml$/.test(f.name)) {
      f.data = utf8Encode(fillXml(utf8Decode(f.data), values));
    }
  }
  return bytesToBase64(writeZip(files));
}

// ------------------------------------------------------------------ filling

function fillXml(xml: string, values: { [key: string]: string | number | boolean | null }): string {
  // Rejoin placeholders that Word split across runs: drop the tags inside {{ ... }}
  xml = xml.replace(/\{(?:<[^>]*>)*\{(?:[^{}<]|<[^>]*>)*?\}(?:<[^>]*>)*\}/g,
    (m: string) => m.replace(/<[^>]*>/g, ""));

  // Repeat each table row holding {{List.Field}} placeholders once per item in values.List
  xml = xml.replace(/<w:tr[ >](?:(?!<\/w:tr>)[\s\S])*<\/w:tr>/g, (row: string) => {
    const m = /\{\{\s*([A-Za-z0-9_]+)\.[A-Za-z0-9_]+\s*\}\}/.exec(row);
    if (!m) return row;
    const list = m[1];
    const v = values[list];
    let items: { [key: string]: string | number | boolean | null }[] = [];
    if (typeof v === "string" && v.trim() !== "") {
      const parsed = JSON.parse(v) as { [key: string]: string | number | boolean | null }[];
      if (Array.isArray(parsed)) items = parsed;
    }
    const empty = items.length === 0;
    if (empty) items = [{}];   // keep one blank row
    const field = new RegExp("\\{\\{\\s*" + list + "\\.([A-Za-z0-9_]+)\\s*\\}\\}", "g");
    return items.map((item, i) => row.replace(field, (p: string, name: string) => {
      const fv = item[name] !== undefined ? item[name] : (name === "No" && !empty ? i + 1 : null);
      return fv === undefined || fv === null ? "" : toWordText(String(fv));
    })).join("");
  });

  xml = xml.replace(/\{\{\s*([A-Za-z0-9_]+)\s*\}\}/g, (m: string, key: string) => {
    const v = values[key];
    if (key.indexOf("chk") === 0) {
      const on = v === true || v === 1 || (typeof v === "string" && /^(true|yes|1)$/i.test(v.trim()));
      return on ? "☒" : "☐";   // ☒ / ☐
    }
    if (v === undefined || v === null) return "";
    return toWordText(String(v));
  });

  // keep spaces at the start or end of filled values
  return xml.replace(/<w:t>/g, '<w:t xml:space="preserve">');
}

function toWordText(s: string): string {
  return s
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;")
    .replace(/\r\n|\r|\n/g, '</w:t><w:br/><w:t xml:space="preserve">');
}

// ------------------------------------------------------------------ zip

interface ZipFile { name: string; data: Uint8Array; }

function u16(b: Uint8Array, i: number): number { return b[i] | (b[i + 1] << 8); }
function u32(b: Uint8Array, i: number): number { return (b[i] | (b[i + 1] << 8) | (b[i + 2] << 16) | (b[i + 3] << 24)) >>> 0; }

function readZip(b: Uint8Array): ZipFile[] {
  let eocd = -1;
  for (let i = b.length - 22; i >= 0; i--) { if (u32(b, i) === 0x06054b50) { eocd = i; break; } }
  if (eocd < 0) throw new Error("The template is not a .docx (zip) file.");
  const count = u16(b, eocd + 10);
  let p = u32(b, eocd + 16);
  const files: ZipFile[] = [];
  for (let n = 0; n < count; n++) {
    if (u32(b, p) !== 0x02014b50) throw new Error("Damaged .docx (central directory).");
    const method = u16(b, p + 10);
    const compSize = u32(b, p + 20);
    const nameLen = u16(b, p + 28), extraLen = u16(b, p + 30), commentLen = u16(b, p + 32);
    const local = u32(b, p + 42);
    const name = utf8Decode(b.subarray(p + 46, p + 46 + nameLen));
    const start = local + 30 + u16(b, local + 26) + u16(b, local + 28);
    const raw = b.subarray(start, start + compSize);
    let data: Uint8Array;
    if (method === 0) data = raw.slice(0);
    else if (method === 8) data = inflateRaw(raw);
    else throw new Error("Unsupported compression in " + name);
    files.push({ name: name, data: data });
    p += 46 + nameLen + extraLen + commentLen;
  }
  return files;
}

// Writes the files back uncompressed ("stored"); Word opens these normally.
function writeZip(files: ZipFile[]): Uint8Array {
  const names = files.map((f) => utf8Encode(f.name));
  const crcs = files.map((f) => crc32(f.data));
  let size = 22;
  files.forEach((f, i) => { size += 30 + names[i].length + f.data.length + 46 + names[i].length; });
  const out = new Uint8Array(size);
  let p = 0;
  const w16 = (v: number) => { out[p++] = v & 255; out[p++] = (v >>> 8) & 255; };
  const w32 = (v: number) => { w16(v & 0xffff); w16((v >>> 16) & 0xffff); };
  const DOS_DATE = (0 << 9) | (1 << 5) | 1;   // 1 Jan 1980
  const offsets: number[] = [];

  files.forEach((f, i) => {
    offsets.push(p);
    w32(0x04034b50); w16(20); w16(0); w16(0); w16(0); w16(DOS_DATE);
    w32(crcs[i]); w32(f.data.length); w32(f.data.length);
    w16(names[i].length); w16(0);
    out.set(names[i], p); p += names[i].length;
    out.set(f.data, p); p += f.data.length;
  });
  const cdStart = p;
  files.forEach((f, i) => {
    w32(0x02014b50); w16(20); w16(20); w16(0); w16(0); w16(0); w16(DOS_DATE);
    w32(crcs[i]); w32(f.data.length); w32(f.data.length);
    w16(names[i].length); w16(0); w16(0); w16(0); w16(0); w32(0); w32(offsets[i]);
    out.set(names[i], p); p += names[i].length;
  });
  const cdSize = p - cdStart;
  w32(0x06054b50); w16(0); w16(0); w16(files.length); w16(files.length);
  w32(cdSize); w32(cdStart); w16(0);
  return out;
}

let CRC_TABLE: number[] = [];
function crc32(b: Uint8Array): number {
  if (CRC_TABLE.length === 0) {
    for (let n = 0; n < 256; n++) {
      let c = n;
      for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
      CRC_TABLE.push(c >>> 0);
    }
  }
  let crc = 0xffffffff;
  for (let i = 0; i < b.length; i++) crc = CRC_TABLE[(crc ^ b[i]) & 255] ^ (crc >>> 8);
  return (crc ^ 0xffffffff) >>> 0;
}

// ------------------------------------------------------------------ inflate (raw DEFLATE)

interface Huffman { count: number[]; symbol: number[]; }

const LEN_BASE = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258];
const LEN_EXTRA = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0];
const DIST_BASE = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577];
const DIST_EXTRA = [0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13];
const CL_ORDER = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15];

function buildHuffman(lengths: number[]): Huffman {
  const count: number[] = [];
  for (let i = 0; i < 16; i++) count.push(0);
  for (const l of lengths) count[l]++;
  count[0] = 0;
  const offs: number[] = [0, 0];
  for (let i = 1; i < 15; i++) offs.push(offs[i] + count[i]);
  const symbol: number[] = lengths.map(() => 0);
  lengths.forEach((l, s) => { if (l !== 0) symbol[offs[l]++] = s; });
  return { count: count, symbol: symbol };
}

function inflateRaw(data: Uint8Array): Uint8Array {
  let out = new Uint8Array(Math.max(1024, data.length * 4));
  let outLen = 0;
  let pos = 0, bitBuf = 0, bitCnt = 0;

  const put = (v: number) => {
    if (outLen === out.length) { const bigger = new Uint8Array(out.length * 2); bigger.set(out); out = bigger; }
    out[outLen++] = v;
  };
  const bits = (n: number): number => {
    while (bitCnt < n) {
      if (pos >= data.length) throw new Error("Damaged .docx (data ends early).");
      bitBuf |= data[pos++] << bitCnt; bitCnt += 8;
    }
    const v = bitBuf & ((1 << n) - 1);
    bitBuf >>>= n; bitCnt -= n;
    return v;
  };
  const decode = (h: Huffman): number => {
    let code = 0, first = 0, index = 0;
    for (let len = 1; len < 16; len++) {
      code |= bits(1);
      const c = h.count[len];
      if (code - c < first) return h.symbol[index + (code - first)];
      index += c; first += c; first <<= 1; code <<= 1;
    }
    throw new Error("Damaged .docx (bad Huffman code).");
  };

  let fixedLit: Huffman | null = null, fixedDist: Huffman | null = null;
  let last = 0;
  do {
    last = bits(1);
    const type = bits(2);
    if (type === 0) {
      bitBuf = 0; bitCnt = 0;                      // skip to the next byte
      const len = u16(data, pos); pos += 4;
      for (let i = 0; i < len; i++) put(data[pos++]);
      continue;
    }
    let lit: Huffman, dist: Huffman;
    if (type === 1) {
      if (!fixedLit || !fixedDist) {
        const l: number[] = [];
        for (let i = 0; i < 288; i++) l.push(i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : 8);
        const d: number[] = [];
        for (let i = 0; i < 30; i++) d.push(5);
        fixedLit = buildHuffman(l); fixedDist = buildHuffman(d);
      }
      lit = fixedLit as Huffman; dist = fixedDist as Huffman;
    } else if (type === 2) {
      const nlen = bits(5) + 257, ndist = bits(5) + 1, ncode = bits(4) + 4;
      const cl: number[] = [];
      for (let i = 0; i < 19; i++) cl.push(0);
      for (let i = 0; i < ncode; i++) cl[CL_ORDER[i]] = bits(3);
      const clh = buildHuffman(cl);
      const lengths: number[] = [];
      while (lengths.length < nlen + ndist) {
        const sym = decode(clh);
        if (sym < 16) lengths.push(sym);
        else {
          let rep = 0, val = 0;
          if (sym === 16) { val = lengths[lengths.length - 1]; rep = 3 + bits(2); }
          else if (sym === 17) rep = 3 + bits(3);
          else rep = 11 + bits(7);
          for (let i = 0; i < rep; i++) lengths.push(val);
        }
      }
      lit = buildHuffman(lengths.slice(0, nlen));
      dist = buildHuffman(lengths.slice(nlen));
    } else throw new Error("Damaged .docx (bad block type).");

    for (;;) {
      const sym = decode(lit);
      if (sym < 256) put(sym);
      else if (sym === 256) break;
      else {
        const li = sym - 257;
        const len = LEN_BASE[li] + bits(LEN_EXTRA[li]);
        const di = decode(dist);
        const d = DIST_BASE[di] + bits(DIST_EXTRA[di]);
        for (let i = 0; i < len; i++) put(out[outLen - d]);
      }
    }
  } while (!last);
  return out.slice(0, outLen);
}

// ------------------------------------------------------------------ text and base64

function utf8Decode(b: Uint8Array): string {
  const parts: string[] = [];
  let units: number[] = [];
  for (let i = 0; i < b.length;) {
    const c = b[i++];
    let cp = c;
    if (c >= 0xf0) { cp = ((c & 7) << 18) | ((b[i++] & 63) << 12) | ((b[i++] & 63) << 6) | (b[i++] & 63); }
    else if (c >= 0xe0) { cp = ((c & 15) << 12) | ((b[i++] & 63) << 6) | (b[i++] & 63); }
    else if (c >= 0xc0) { cp = ((c & 31) << 6) | (b[i++] & 63); }
    if (cp > 0xffff) { cp -= 0x10000; units.push(0xd800 + (cp >> 10), 0xdc00 + (cp & 1023)); }
    else units.push(cp);
    if (units.length > 8000) { parts.push(String.fromCharCode(...units)); units = []; }
  }
  parts.push(String.fromCharCode(...units));
  return parts.join("");
}

function utf8Encode(s: string): Uint8Array {
  const out: number[] = [];
  for (let i = 0; i < s.length; i++) {
    let c = s.charCodeAt(i);
    if (c >= 0xd800 && c < 0xdc00 && i + 1 < s.length) {
      const c2 = s.charCodeAt(i + 1);
      if (c2 >= 0xdc00 && c2 < 0xe000) { c = 0x10000 + ((c - 0xd800) << 10) + (c2 - 0xdc00); i++; }
    }
    if (c < 0x80) out.push(c);
    else if (c < 0x800) out.push(0xc0 | (c >> 6), 0x80 | (c & 63));
    else if (c < 0x10000) out.push(0xe0 | (c >> 12), 0x80 | ((c >> 6) & 63), 0x80 | (c & 63));
    else out.push(0xf0 | (c >> 18), 0x80 | ((c >> 12) & 63), 0x80 | ((c >> 6) & 63), 0x80 | (c & 63));
  }
  return new Uint8Array(out);
}

const B64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";

function base64ToBytes(s: string): Uint8Array {
  s = s.replace(/[^A-Za-z0-9+/]/g, "");
  const out = new Uint8Array(Math.floor(s.length * 3 / 4));
  let buf = 0, n = 0, p = 0;
  for (let i = 0; i < s.length; i++) {
    buf = (buf << 6) | B64.indexOf(s.charAt(i)); n += 6;
    if (n >= 8) { n -= 8; out[p++] = (buf >> n) & 255; }
  }
  return out.slice(0, p);
}

function bytesToBase64(b: Uint8Array): string {
  const parts: string[] = [];
  for (let i = 0; i < b.length; i += 3) {
    const n = (b[i] << 16) | ((i + 1 < b.length ? b[i + 1] : 0) << 8) | (i + 2 < b.length ? b[i + 2] : 0);
    parts.push(B64.charAt((n >> 18) & 63) + B64.charAt((n >> 12) & 63) +
      (i + 1 < b.length ? B64.charAt((n >> 6) & 63) : "=") + (i + 2 < b.length ? B64.charAt(n & 63) : "="));
  }
  return parts.join("");
}
