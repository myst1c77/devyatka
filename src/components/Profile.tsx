"use client";
import { sitePath } from "../site-path";
import { useEffect, useRef, useState } from "react";
import dynamic from "next/dynamic";
import { Entry, ClubPeriod, heroes, dateRu, paper, norm } from "../types";
import Icon from "./Icons";
import s from "./Profile.module.css";
const FigureViewer = dynamic(() => import("./FigureViewer"), {
  ssr: false,
  loading: () => (
    <div className={s.viewerLoading} role="status">
      Загружаем фигурку…
    </div>
  ),
});
function LinkOut({
  href,
  children,
}: {
  href: string;
  children: React.ReactNode;
}) {
  return (
    <a href={href} target="_blank" rel="noreferrer">
      {children} <Icon name="link" size={13} />
    </a>
  );
}

function clubKey(value: string) {
  return norm(value)
    .replace(/\s*\(loan\)\s*/g, "")
    .replace(/[^a-zа-я0-9]/g, "");
}
function scoredPeriod(player: Entry, club: ClubPeriod) {
  const candidates = (player.clubBreakdown || []).filter((x) =>
    [club.en, club.name].some((n) => n && clubKey(x.club) === clubKey(n)),
  );
  if (
    candidates.length === 1 &&
    player.career.clubs.filter((c) => c.name === club.name).length === 1
  )
    return candidates[0];
  const byYear = candidates.filter((x) => {
    const start = Number.parseInt(String(x.from), 10),
      end = Number.parseInt(String(x.to), 10);
    return (
      start <= Number(club.end || 2100) &&
      end >= Number(club.start) - 1 &&
      Boolean(/\(loan\)/i.test(x.club)) === Boolean(club.loan)
    );
  });
  return byYear.length === 1 ? byYear[0] : undefined;
}
export default function Profile({
  p,
  previous,
  next,
}: {
  p: Entry;
  previous: { id: string; name: string } | null;
  next: { id: string; name: string } | null;
}) {
  const c = p.career,
    clubs = c.clubs;
  const [model, setModel] = useState(false),
    [period, setPeriod] = useState(() =>
      clubs.reduce(
        (best, club, i) =>
          (scoredPeriod(p, club)?.goals ?? club.leagueGoals ?? -1) >
          (scoredPeriod(p, clubs[best])?.goals ??
            clubs[best]?.leagueGoals ??
            -1)
            ? i
            : best,
        0,
      ),
    );
  useEffect(() => {
    if (new URLSearchParams(location.search).get("view") === "3d")
      setModel(true);
  }, []);
  const periodDetails = useRef<HTMLDivElement>(null);
  function selectPeriod(index: number) {
    setPeriod(index);
    if (window.matchMedia("(max-width:560px)").matches) {
      requestAnimationFrame(() =>
        periodDetails.current?.scrollIntoView({
          block: "nearest",
          behavior: window.matchMedia("(prefers-reduced-motion:reduce)").matches
            ? "instant"
            : "smooth",
        }),
      );
    }
  }
  const selected = clubs[period],
    selectedScore = selected ? scoredPeriod(p, selected) : undefined;
  function inSelectedPeriod(item: { club?: string; year?: number }) {
    if (!selected || item.club !== selected.name) return false;
    if (item.year)
      return (
        item.year >= Number(selected.start) &&
        item.year <= Number(selected.end || 2100)
      );
    return clubs.filter((club) => club.name === selected.name).length === 1;
  }
  const selectedGallery = (c.gallery || []).filter(inSelectedPeriod);
  const endYear = clubs
    .map((t) => Number(t.end) || 0)
    .reduce((a, b) => Math.max(a, b), 0);
  const firstYear = clubs
    .map((t) => Number(t.start))
    .reduce((a, b) => Math.min(a, b), Infinity);
  const position = c.position;
  const photo = c.photo,
    hero = heroes.includes(p.id),
    poster = hero
      ? "/img/" + p.id + ".webp"
      : photo?.src || "/figures/" + p.id + ".webp";
  const longest = Math.max(...p.name.split(" ").map((w) => w.length));
  const eraColor = selected ? paper(selected.name) : paper(p.id);
  const footage = c.clips || [],
    income = c.income || [];
  return (
    <article className="wrap">
      <div className={s.path}>
        <a href={sitePath("/#ranking")}>
          <Icon name="left" size={14} />К рейтингу
        </a>
        <div>
          {previous && (
            <a
              aria-label={"Предыдущий игрок: " + previous.name}
              title={previous.name}
              href={sitePath("/player/" + previous.id + "/")}
            >
              <Icon name="left" size={15} />
            </a>
          )}
          {next && (
            <a
              aria-label={"Следующий игрок: " + next.name}
              title={next.name}
              href={sitePath("/player/" + next.id + "/")}
            >
              <Icon name="right" size={15} />
            </a>
          )}
        </div>
      </div>
      <section className={s.profileHero}>
        <div className={s.bio}>
          <div className="eyebrow">
            <i className="redRule" />№ {String(p.rank).padStart(2, "0")} в
            рейтинге
          </div>
          <h1
            style={
              {
                "--name-size":
                  longest >= 12 ? "4.6vw" : longest >= 9 ? "5.5vw" : "7vw",
                viewTransitionName: "name-" + p.id,
              } as React.CSSProperties
            }
          >
            {p.name.split(" ").map((word, i) => (
              <span key={i}>{word} </span>
            ))}
          </h1>
          <p className={s.country}>
            {p.country}
            {position && <span className={s.position}> / {position}</span>}
          </p>
          <div className={s.current}>
            <small>
              {c.status === "retired" ? "Игровая карьера" : "Текущий клуб"}
            </small>
            <strong>
              {c.status === "retired"
                ? "Завершил карьеру" +
                  (endYear ? " · " + firstYear + "–" + endYear : "")
                : c.currentClub || "Свободный агент"}
            </strong>
          </div>
        </div>
        <div className={s.stage} style={{ backgroundColor: paper(p.id) }}>
          {model ? (
            <FigureViewer
              id={p.id}
              name={p.name}
              autoOpen
              onClose={() => setModel(false)}
              poster={"/figures/" + p.id + ".webp"}
            />
          ) : (
            <img
              className={!hero && !photo ? s.sculpt : s.stagePhoto}
              src={sitePath(poster)}
              alt={
                hero && p.id === "thierry-henry"
                  ? "Иллюстрированный портрет Тьерри Анри"
                  : p.name
              }
            />
          )}
          {!model && (
            <button onClick={() => setModel(true)} className={s.viewSwitch}>
              <Icon name="cube" size={17} />
              Смотреть в 3D
            </button>
          )}
        </div>
        <div className={s.total}>
          <strong style={{ viewTransitionName: "goals-" + p.id }}>
            {p.goals}
          </strong>
          <h2>Голов за карьеру</h2>
          <div>
            <small>За клубы</small>
            <b>{p.clubGoals ?? "—"}</b>
          </div>
          <div>
            <small>За сборную</small>
            <b>{p.countryGoals ?? "—"}</b>
          </div>
        </div>
      </section>
      <nav className={s.sectionNav} aria-label="Разделы профиля">
        <a href="#career">Клубная карьера</a>
        {(photo || footage.length > 0) && <a href="#media">Фото и видео</a>}
        <a href="#income">Источники дохода</a>
        <a href="#sources">Источники данных</a>
      </nav>
      <section className={s.section} id="career">
        <div className={s.secTitle}>
          <div className="eyebrow">
            <i className="redRule" />
            История команд
          </div>
          <h2>КЛУБНАЯ КАРЬЕРА</h2>
        </div>
        <div className={s.careerGrid}>
          <div className={s.periods} aria-label="Периоды карьеры">
            {clubs.map((t, i) => (
              <button
                aria-pressed={i === period}
                key={i}
                onClick={() => selectPeriod(i)}
              >
                <span>
                  {t.start}{" "}
                  {t.end && String(t.end) !== String(t.start)
                    ? "— " + t.end
                    : !t.end
                      ? "— н. в."
                      : ""}
                </span>
                <b>{t.name}</b>
                {t.loan && <small>Аренда</small>}
                <Icon name="right" size={16} />
              </button>
            ))}
          </div>
          {selected && (
            <div
              ref={periodDetails}
              className={s.periodCard}
              style={{ background: eraColor }}
            >
              <div className="eyebrow">Клубный период</div>
              <h3>{selected.name}</h3>
              <p>
                {selected.start}
                {selected.end && String(selected.end) !== String(selected.start)
                  ? " — " + selected.end
                  : !selected.end
                    ? " — настоящее время"
                    : ""}
                {selected.loan ? " · аренда" : ""}
              </p>
              {(selectedScore ||
                selected.leagueApps != null ||
                selected.leagueGoals != null) && (
                <div className={s.eraNumbers}>
                  {selectedScore && (
                    <div>
                      <strong>{selectedScore.goals}</strong>
                      <small>голов во всех турнирах</small>
                    </div>
                  )}
                  {selected.leagueApps != null && (
                    <div>
                      <strong>{selected.leagueApps}</strong>
                      <small>матчей в лиге</small>
                    </div>
                  )}
                  {selected.leagueGoals != null && (
                    <div>
                      <strong>{selected.leagueGoals}</strong>
                      <small>голов в лиге</small>
                    </div>
                  )}
                </div>
              )}
              {selectedGallery.map((img) => (
                <figure className={s.eraPhoto} key={img.src}>
                  <a href={img.sourceUrl} rel="noreferrer" target="_blank">
                    <img
                      src={sitePath(img.src)}
                      alt={img.title || selected.name}
                      loading="lazy"
                    />
                  </a>
                  <figcaption>
                    {img.title} · {img.credit} ·{" "}
                    {img.licenseUrl ? (
                      <LinkOut href={img.licenseUrl}>{img.license}</LinkOut>
                    ) : (
                      img.license
                    )}
                  </figcaption>
                </figure>
              ))}
              {footage.filter(inSelectedPeriod).map((f) => (
                <LinkOut key={f.url} href={f.url}>
                  {f.title}
                </LinkOut>
              ))}
            </div>
          )}
        </div>
      </section>
      {(photo || footage.length > 0) && (
        <section className={s.section} id="media">
          <div className={s.secTitle}>
            <h2>ФОТО И ВИДЕО</h2>
          </div>
          <div className={s.mediaGrid}>
            {photo && (
              <figure className={s.photoCard}>
                <a href={photo.sourceUrl} target="_blank" rel="noreferrer">
                  <img
                    loading="lazy"
                    src={sitePath(photo.src)}
                    alt={"Архивное фото · " + p.name}
                  />
                </a>
                <figcaption>
                  {photo.credit} ·{" "}
                  {photo.licenseUrl ? (
                    <LinkOut href={photo.licenseUrl}>{photo.license}</LinkOut>
                  ) : (
                    photo.license
                  )}
                </figcaption>
              </figure>
            )}
            {footage.length > 0 && (
              <div className={s.clips}>
                {footage.map((f, i) => (
                  <a href={f.url} key={i} rel="noreferrer" target="_blank">
                    <span>
                      <Icon name="play" />
                    </span>
                    <b>{f.title}</b>
                    <Icon name="link" size={14} />
                  </a>
                ))}
              </div>
            )}
          </div>
        </section>
      )}
      <section className={s.section} id="income">
        <div className={s.secTitle}>
          <h2>ДОХОДЫ И ПАРТНЁРСТВА</h2>
        </div>
        {income.length > 0 ? (
          <div className={s.income}>
            {income.map((x, i) => (
              <div key={i}>
                <div className="eyebrow">{x.year || "Публичные сведения"}</div>
                <h3>{x.label}</h3>
                <p>{x.detail}</p>
                <LinkOut href={x.sourceUrl || c.source.url}>Источник</LinkOut>
              </div>
            ))}
          </div>
        ) : (
          <p className={s.noData}>
            В архиве пока нет опубликованных сведений о контрактах и других
            доходах этого игрока.
          </p>
        )}
      </section>
      <section className={s.sources} id="sources">
        <h2>ДАННЫЕ И ИСТОЧНИКИ</h2>
        <p>
          Статистика голов на {dateRu(p.asOf)}. Клубная история проверена{" "}
          {dateRu(c.asOf)}.
        </p>
        {p.methodology && <p>{p.methodology}</p>}
        <div>
          {[...p.sources, c.source]
            .filter(
              (v, i, a) => v?.url && a.findIndex((s) => s?.url === v.url) === i,
            )
            .map((src) => (
              <LinkOut key={src.url} href={src.url}>
                {src.label}
              </LinkOut>
            ))}
          <a href={sitePath("/about/")}>Методика рейтинга</a>
        </div>
      </section>
    </article>
  );
}
