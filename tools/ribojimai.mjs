// Eismo ribojimai (AB „Via Lietuva“, eismoinfo.lt) naršyklei: tie patys laukai, trumpesnės linijos
import fs from "node:fs";
const r = await fetch("https://restrictions.eismoinfo.lt/", { headers: { "User-Agent": "Reiso-duomenys/1.0" }, signal: AbortSignal.timeout(60000) });
if (!r.ok) throw new Error("HTTP " + r.status);
const j = await r.json(); if (!Array.isArray(j) || !j.length) throw new Error("tuščia");
const thin = s => { const c = String(s || "").trim().split(/\s+/), p = []; for (let i = 0; i + 1 < c.length; i += 2) p.push(c[i] + " " + c[i + 1]); const k = Math.ceil(p.length / 60); return p.filter((_, i) => i % k === 0 || i === p.length - 1).join(" "); };
const L = j.map(x => ({ location: { polyline: thin(x.location?.polyline), direction: x.location?.direction, street: x.location?.street }, restrictions: (x.restrictions || []).map(y => ({ restrictionType: y.restrictionType, value: y.value })), startTime: x.startTime, endTime: x.endTime, type: x.type, shortDescription: x.shortDescription }));
fs.writeFileSync("ribojimai.json", JSON.stringify({ t: Math.floor(Date.now() / 1000), L }));
console.log("::notice::ribojimų " + L.length + ", " + Math.round(fs.statSync("ribojimai.json").size / 1024) + " KB");
