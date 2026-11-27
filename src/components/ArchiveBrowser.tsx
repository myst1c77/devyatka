"use client";
import { sitePath } from "../site-path";
import { useMemo, useState } from "react";
import { AnimatePresence, motion, useReducedMotion } from "motion/react";
import { IndexItem, heroes, norm, paper } from "../types";
import Icon from "./Icons";
import styles from "./ArchiveBrowser.module.css";
export function Spotlight({ items }: { items: IndexItem[] }) {
  const [slide, setSlide] = useState(0),
    reduced = useReducedMotion();
  const f = items.find((p) => p.id === heroes[slide])!;
  const teams = ["Арсенал", "Барселона", "Сантос"];
  return (
    <section className={styles.hero}>
      <div className={styles.heroCopy}>
        <div className="eyebrow">
          <i className="redRule" /> Футбол в лицах
        </div>
        <h1>
          АТЛАС
          <br />
          БОМБАРДИРОВ<span>.</span>
        </h1>
        <p>
          Сто футболистов в истории игры. Их голы, клубные эпохи и коллекционные
          3D-фигурки.
        </p>
        <div className={styles.heroActions}>
          <a className="button dark" href="#ranking">
            <Icon name="list" />К рейтингу
          </a>
          <a className="textAction" href={sitePath("/collection/")}>
            <Icon name="cube" />
            Коллекция 3D
          </a>
        </div>
      </div>
      <div
        className={styles.spotlight}
        aria-roledescription="карусель"
        aria-label="Игроки обложки"
      >
        <AnimatePresence initial={false}>
          <motion.a
            key={f.id}
            className={styles.cover}
            href={sitePath("/player/" + f.id + "/")}
            aria-label={"Профиль — " + f.name}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: reduced ? 0 : 0.26 }}
          >
            <img
              src={sitePath("/img/" + f.id + ".webp")}
              alt=""
              fetchPriority={slide === 0 ? "high" : "auto"}
            />
            <span className={styles.coverShade} />
            <span className={styles.coverTag}>
              <i />
              Игрок обложки
            </span>
            <span className={styles.coverLegend}>
              <small>
                {f.country} <b> / </b> {teams[slide]}
              </small>
              <strong>{f.name}</strong>
            </span>
          </motion.a>
        </AnimatePresence>
        <div className={styles.slides}>
          <span aria-live="polite">
            {String(slide + 1).padStart(2, "0")} <em>/ 03</em>
          </span>
          <button
            aria-label="Предыдущая обложка"
            onClick={() => setSlide((slide + 2) % 3)}
          >
            <Icon name="left" size={17} />
          </button>
          <button
            aria-label="Следующая обложка"
            onClick={() => setSlide((slide + 1) % 3)}
          >
            <Icon name="right" size={17} />
          </button>
        </div>
      </div>
    </section>
  );
}
export function ArchiveBrowser({
  items,
  collection = false,
}: {
  items: IndexItem[];
  collection?: boolean;
}) {
  const [status, setStatus] = useState("all"),
    [country, setCountry] = useState(""),
    [query, setQuery] = useState(""),
    [limit, setLimit] = useState(collection ? 16 : 20);
  const [hovered, setHovered] = useState<string | null>(null);
  const countries = useMemo(
    () =>
      [...new Set(items.flatMap((p) => p.country.split(" / ")))].sort((a, b) =>
        a.localeCompare(b, "ru"),
      ),
    [items],
  );
  const filtered = items.filter(
    (p) =>
      (status === "all" ||
        (status === "active"
          ? p.status !== "retired"
          : p.status === "retired")) &&
      (!country || p.country.split(" / ").includes(country)) &&
      (!query ||
        norm(p.name + " " + p.en + " " + p.team).includes(norm(query))),
  );
  function clear() {
    setStatus("all");
    setCountry("");
    setQuery("");
    setLimit(collection ? 16 : 20);
  }
  return (
    <section id={collection ? "figures" : "ranking"} className={styles.archive}>
      <div className={styles.rankTop}>
        <div>
          <div className="eyebrow">
            <i className="redRule" />
            {collection ? "Трёхмерный архив" : "Таблица голов"}
          </div>
          {collection ? (
            <h1>
              КОЛЛЕКЦИЯ <span className={styles.red}>3D</span>
            </h1>
          ) : (
            <h2>
              РЕЙТИНГ ИГРОКОВ<sup>{items.length}</sup>
            </h2>
          )}
        </div>
        {collection ? (
          <p>Выбери фигурку, чтобы рассмотреть её со всех сторон.</p>
        ) : (
          <a href={sitePath("/about/")} className={styles.method}>
            <Icon name="info" size={16} />
            Как считаем голы
          </a>
        )}
      </div>
      <div className={styles.filterBar}>
        <div className={styles.tabs} aria-label="Статус игрока">
          {[
            ["all", "Все"],
            ["active", "Действующие"],
            ["retired", "Завершили карьеру"],
          ].map(([value, text]) => (
            <button
              key={value}
              aria-pressed={status === value}
              onClick={() => {
                setStatus(value);
                setLimit(20);
              }}
            >
              {text}
            </button>
          ))}
        </div>
        <div className={styles.filterFields}>
          <label className={styles.country}>
            <Icon name="globe" size={16} />
            <select
              aria-label="Фильтр по стране"
              value={country}
              onChange={(e) => {
                setCountry(e.target.value);
                setLimit(20);
              }}
            >
              <option value="">Все страны</option>
              {countries.map((c) => (
                <option key={c}>{c}</option>
              ))}
            </select>
            <Icon name="down" size={13} />
          </label>
          <label className={styles.localSearch}>
            <Icon name="search" size={16} />
            <input
              placeholder="Поиск по имени"
              aria-label="Поиск по имени"
              value={query}
              onChange={(e) => {
                setQuery(e.target.value);
                setLimit(20);
              }}
            />
          </label>
        </div>
      </div>
      {collection ? (
        <div className={styles.grid}>
          {filtered.slice(0, limit).map((p) => (
            <a
              className={styles.figureCard}
              key={p.id}
              href={sitePath("/player/" + p.id + "/?view=3d")}
            >
              <div style={{ backgroundColor: paper(p.id) }}>
                <span className={styles.cardCube}>
                  <Icon name="cube" />
                </span>
                <img loading="lazy" src={sitePath("/figures/" + p.id + ".webp")} alt="" />
              </div>
              <h3>{p.name}</h3>
              <p>
                {p.country}
                <span>
                  {p.goals} <small>гол.</small>
                </span>
              </p>
            </a>
          ))}
        </div>
      ) : (
        <div
          className={styles.table}
          role="table"
          aria-label="По голам за карьеру"
        >
          <div className={styles.head} role="row">
            <span role="columnheader">№</span>
            <span role="columnheader">Футболист</span>
            <span role="columnheader">Страна</span>
            <span role="columnheader">Клуб / статус</span>
            <span role="columnheader" aria-sort="descending">
              Голы ↓
            </span>
            <span />
          </div>
          {filtered.slice(0, limit).map((p) => (
            <div
              key={p.id}
              className={styles.row}
              role="row"
              onMouseEnter={() => setHovered(p.id)}
              onMouseLeave={() => setHovered(null)}
              onFocus={() => setHovered(p.id)}
              onBlur={() => setHovered(null)}
            >
              <span role="cell" className={styles.rank}>
                {String(p.rank).padStart(2, "0")}
              </span>
              <div role="cell" className={styles.playerCell}>
                <div style={{ background: paper(p.id) }}>
                  <img
                    className={p.thumb ? styles.rowPhoto : ""}
                    src={sitePath(p.thumb || "/figures/" + p.id + ".webp")}
                    loading="lazy"
                    alt=""
                  />
                </div>
                <section>
                  <a
                    href={sitePath("/player/" + p.id + "/")}
                    style={{ viewTransitionName: "name-" + p.id }}
                  >
                    {p.name}
                  </a>
                  <small className={styles.mobileSub}>
                    {p.team || p.country}
                  </small>
                </section>
              </div>
              <span role="cell" className={styles.tableCountry}>
                {p.country}
              </span>
              <span role="cell" className={styles.tableClub}>
                {p.status === "retired"
                  ? "Завершил карьеру"
                  : p.team || "Без клуба"}
              </span>
              <strong
                role="cell"
                style={{ viewTransitionName: "goals-" + p.id }}
              >
                {p.goals}
              </strong>
              <span className={styles.rowMore} aria-hidden="true">
                <Icon name="right" size={15} />
              </span>
              {hovered === p.id && (
                <aside
                  className={styles.hoverPortrait}
                  aria-hidden="true"
                  style={{ backgroundColor: paper(p.id) }}
                >
                  <img src={sitePath(p.thumb || "/figures/" + p.id + ".webp")} alt="" />
                  <b>{p.name}</b>
                </aside>
              )}
            </div>
          ))}
        </div>
      )}
      {!filtered.length && (
        <div className="empty">
          <h3>Игроков не найдено</h3>
          <button className="button light" onClick={clear}>
            Сбросить фильтры
          </button>
        </div>
      )}
      {filtered.length > 0 && (
        <div className={styles.pager}>
          <span aria-live="polite">
            Показано {Math.min(limit, filtered.length)} из {filtered.length}
          </span>
          {limit < filtered.length && (
            <button
              className="button light"
              onClick={() => setLimit(limit + 20)}
            >
              Показать ещё {Math.min(20, filtered.length - limit)}
              <Icon name="down" size={15} />
            </button>
          )}
        </div>
      )}
    </section>
  );
}
