import assert from "node:assert/strict";
import { readFile, readdir, stat } from "node:fs/promises";
import { createHash } from "node:crypto";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("../", import.meta.url));
const data = JSON.parse(
  await readFile(join(root, "src/generated/archive.json"), "utf8"),
);
const out = join(root, "out");
const slugs = new Set(data.map((p) => p.id));
const models = new Set();
const renders = new Set();
const counts = {
  profiles: 0,
  spells: 0,
  photos: 0,
  clips: 0,
  documentedIncome: 0,
};
assert.equal(slugs.size, 100);
assert.deepEqual(new Set(await readdir(join(out, "player"))), slugs);
for (const route of ["index.html", "about/index.html", "collection/index.html"])
  await stat(join(out, route));
for (const [i, p] of data.entries()) {
  assert.match(p.id, /^[a-z0-9-]+$/);
  assert(p.name && p.en && p.country && p.sources.length > 0, p.id);
  assert.equal(p.goals, p.clubGoals + p.countryGoals, p.id);
  assert.equal(p.rank, 1 + data.filter((x) => x.goals > p.goals).length, p.id);
  assert(!i || data[i - 1].goals >= p.goals);
  assert.match(p.asOf, /^\d{4}-\d{2}-\d{2}$/);
  assert(
    p.career.clubs.length > 0 && p.career.source.url.startsWith("https://"),
    p.id,
  );
  assert(p.career.status !== "active" || p.career.currentClub, p.id);
  const html = await readFile(join(out, "player", p.id, "index.html"), "utf8");
  assert(
    html.includes(p.name) &&
      html.includes("Смотреть в 3D") &&
      html.includes("Голов за карьеру"),
    p.id,
  );
  assert(
    html.includes("КЛУБНАЯ КАРЬЕРА") && html.includes("ДОХОДЫ И ПАРТНЁРСТВА"),
    p.id,
  );
  const glb = await readFile(join(out, "models", p.id + ".glb"));
  assert.equal(glb.toString("ascii", 0, 4), "glTF");
  assert.equal(glb.readUInt32LE(4), 2);
  assert.equal(glb.readUInt32LE(8), glb.length);
  const spec = JSON.parse(glb.toString("utf8", 20, 20 + glb.readUInt32LE(12)));
  assert(spec.meshes.length > 0 && spec.scenes.length > 0, p.id);
  models.add(createHash("sha256").update(glb).digest("hex"));
  const poster = await readFile(join(out, "figures", p.id + ".webp"));
  assert.equal(poster.toString("ascii", 8, 12), "WEBP");
  renders.add(createHash("sha256").update(poster).digest("hex"));
  for (const f of [p.career.photo, ...(p.career.gallery || [])].filter(
    Boolean,
  )) {
    assert(
      f.src.startsWith("/") &&
        f.sourceUrl.startsWith("https://") &&
        f.credit &&
        f.license,
      p.id,
    );
    assert((await stat(join(out, f.src))).size > 1000, p.id);
  }
  for (const t of p.career.clubs) {
    assert(t.name && t.start, p.id);
    if (t.end) assert(Number(t.end) >= Number(t.start), p.id);
  }
  for (const clip of p.career.clips) {
    assert(clip.title && /^https:\/\//.test(clip.url), p.id);
  }
  for (const income of p.career.income) {
    assert(income.label && income.detail, p.id);
    assert(/^https:\/\//.test(income.sourceUrl || p.career.source.url), p.id);
  }
  counts.profiles++;
  counts.spells += p.career.clubs.length;
  counts.photos +=
    Number(Boolean(p.career.photo)) + (p.career.gallery || []).length;
  counts.clips += p.career.clips.length;
  counts.documentedIncome += Number(p.career.income.length > 0);
}
assert.equal(models.size, 100);
assert.equal(renders.size, 100);
assert.equal(data.find((p) => p.id === "thierry-henry").goals, 411);
console.log(
  JSON.stringify(
    { ...counts, uniqueModels: models.size, uniquePosters: renders.size },
    null,
    2,
  ),
);
