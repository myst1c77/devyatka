import { readFile, writeFile } from "node:fs/promises";

const root = new URL("../", import.meta.url);
const json = async (path) => JSON.parse(await readFile(new URL(path, root), "utf8"));
const [players, careers, covers] = await Promise.all([
  json("src/data/players.json"), json("src/data/careers.json"), json("src/data/covers.json"),
]);
function safe(text) {
  return String(text).replaceAll("|", "\\|").replaceAll("[", "\\[").replaceAll("]", "\\]").replace(/\s+/g, " ").trim();
}
function link(label, url) {
  return url ? `[${safe(label)}](<${url}>)` : safe(label);
}
const rows = [
  "# Авторы материалов",
  "",
  "Фотографии загружены с Wikimedia Commons и переведены в WebP. В обложках и превью используется кадрирование. В таблицах приведены авторы, лицензии и страницы оригиналов.",
  "",
  "## Обложки",
  "",
  "Иллюстрация Тьерри Анри создана с помощью ImageGen. Для обложек Месси и Пеле использованы архивные фотографии.",
  "",
  "| Фотография | Автор | Лицензия |",
  "| --- | --- | --- |",
];
for (const p of Object.values(covers)) rows.push(`| ${link(p.file,p.url)} | ${safe(p.author)} | ${link(p.license,p.licenseUrl)} |`);
rows.push("","## Профили и клубные периоды","","| Игрок | Фотография | Автор | Лицензия |","| --- | --- | --- | --- |");
for(const p of [...players].sort((a,b)=>a.name.localeCompare(b.name,"ru"))){
  const c=careers[p.id];
  for(const img of [c.photo,...(c.gallery||[])].filter(Boolean)){
    rows.push(`| ${safe(p.name)} | ${link(img.title || "Портрет",img.sourceUrl)} | ${safe(img.credit)} | ${link(img.license,img.licenseUrl)} |`);
  }
}
rows.push("","## Шрифты и просмотрщик","","- [Oswald](../public/fonts/oswald-OFL.txt) и [Golos Text](../public/fonts/golos-OFL.txt) — SIL Open Font License.","- [model-viewer](https://github.com/google/model-viewer) — [Apache License 2.0](../public/vendor/model-viewer-LICENSE.txt).","","Данные о карьере и источники видеоматериалов доступны в профилях игроков. Таблицу можно обновить командой `node scripts/export-credits.mjs`.","");
await writeFile(new URL("docs/credits.md", root),rows.join("\n"));
