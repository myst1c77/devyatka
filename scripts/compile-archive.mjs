import { readFile, writeFile, rename, mkdir } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { resolve } from "node:path";
import { PGlite } from "@electric-sql/pglite";

const root = fileURLToPath(new URL("../", import.meta.url));
const read = (path) => readFile(resolve(root, path), "utf8");
const [players, careers] = await Promise.all(
  ["src/data/players.json", "src/data/careers.json"].map(async (path) =>
    JSON.parse(await read(path)),
  ),
);
if (players.length !== 100 || Object.keys(careers).length !== players.length) {
  throw new Error("The edition requires 100 complete profiles");
}
// PostgreSQL runs at build time. The published pages require no database credentials.
const db = new PGlite();
try {
  await db.exec(await read("db/archive.sql"));
  await db.transaction(async (tx) => {
    for (const p of players) {
      const { clubs, ...career } = careers[p.id];
      if (!clubs?.length) throw new Error("Missing club history: " + p.id);
      await tx.query(
        "INSERT INTO player VALUES ($1,$2,$3::jsonb,$4::jsonb,$5,$6)",
        [
          p.id,
          p.name,
          JSON.stringify(p),
          JSON.stringify(career),
          p.clubGoals,
          p.countryGoals,
        ],
      );
      await tx.query(
        "INSERT INTO club_period SELECT $1, n, v FROM jsonb_array_elements($2) WITH ORDINALITY AS a(v,n)",
        [p.id, JSON.stringify(clubs)],
      );
    }
  });
  const { rows } = await db.query(`
    SELECT p.scoring || jsonb_build_object(
      'rank', r.rank, 'career', p.career || jsonb_build_object('clubs', periods.clubs)
    ) AS entry
    FROM player p JOIN leaderboard r USING (id)
    JOIN (SELECT player_id, jsonb_agg(details ORDER BY period_index) AS clubs
          FROM club_period GROUP BY player_id) periods ON periods.player_id=p.id
    ORDER BY r.rank, p.name, p.id`);
  const directory = resolve(root, "src/generated");
  await mkdir(directory, { recursive: true });
  const path = resolve(directory, "archive.json");
  await writeFile(path + ".tmp", JSON.stringify(rows.map((r) => r.entry)));
  await rename(path + ".tmp", path);
  console.log(
    "Compiled " + rows.length + " ranked player profiles from PostgreSQL.",
  );
} finally {
  await db.close();
}
