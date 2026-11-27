"use client";
import { sitePath } from "../site-path";
import { useState, useEffect, useRef } from "react";
import { usePathname } from "next/navigation";
import { IndexItem, norm } from "../types";
import Icon from "./Icons";
export function Brand() {
  return (
    <a href={sitePath("/")} className="brand" aria-label="Девятка, главная">
      <span aria-hidden="true" className="pitch">
        <i />
      </span>
      ДЕВЯТКА
    </a>
  );
}
export default function Header({ items }: { items: IndexItem[] }) {
  const path = usePathname(),
    dialog = useRef<HTMLDialogElement>(null),
    input = useRef<HTMLInputElement>(null);
  const [q, setQ] = useState(""),
    [menu, setMenu] = useState(false);
  function search() {
    setQ("");
    if (!dialog.current?.open) dialog.current?.showModal();
    input.current?.focus();
  }
  useEffect(() => {
    function handle(e: KeyboardEvent) {
      if (
        e.key === "/" &&
        !e.ctrlKey &&
        !e.metaKey &&
        !["INPUT", "TEXTAREA", "SELECT"].includes(
          (e.target as HTMLElement)?.tagName,
        )
      ) {
        e.preventDefault();
        search();
      }
    }
    window.addEventListener("keydown", handle);
    return () => window.removeEventListener("keydown", handle);
  }, []);
  const results = items.filter((p) =>
    norm([p.name, p.en, p.country, p.team].join(" ")).includes(norm(q)),
  );
  const links = [
    ["/", "Рейтинг"],
    ["/collection/", "Коллекция 3D"],
    ["/about/", "Об архиве"],
  ];
  return (
    <>
      <header className="mast">
        <div className="wrap mastInner">
          <Brand />
          <span className="brandCol">
            Футбольный
            <br />
            альманах
          </span>
          <nav aria-label="Основное меню" className={menu ? "nav open" : "nav"}>
            {links.map(([href, title]) => (
              <a
                key={href}
                href={sitePath(href)}
                className={
                  (
                    href === "/"
                      ? path === "/"
                      : path.startsWith(href.replace(/\/$/, ""))
                  )
                    ? "current"
                    : ""
                }
              >
                {title}
              </a>
            ))}
          </nav>
          <button
            className="searchToggle"
            onClick={search}
            aria-label="Найти игрока"
          >
            <Icon name="search" />
            <span>Найти игрока</span>
            <kbd>/</kbd>
          </button>
          <button
            className="mobileMenu"
            aria-label="Меню"
            aria-expanded={menu}
            onClick={() => setMenu(!menu)}
          >
            <Icon name={menu ? "close" : "menu"} />
          </button>
        </div>
      </header>
      <dialog
        ref={dialog}
        className="finder"
        onClick={(e) => {
          if (e.target === dialog.current) dialog.current.close();
        }}
      >
        <div className="finderBox">
          <div className="finderTitle">
            <h2>Поиск игрока</h2>
            <button
              className="iconBtn"
              aria-label="Закрыть поиск"
              onClick={() => dialog.current?.close()}
            >
              <Icon name="close" />
            </button>
          </div>
          <label className="field">
            <Icon name="search" />
            <input
              ref={input}
              placeholder="Имя, страна или клуб"
              aria-label="Имя, страна или клуб"
              value={q}
              onChange={(e) => setQ(e.target.value)}
            />
          </label>
          <div className="findResults">
            {results.slice(0, q ? 100 : 6).map((p) => (
              <a key={p.id} href={sitePath("/player/" + p.id + "/")}>
                <span>
                  {p.name}
                  <small>{p.country}</small>
                </span>
                <strong>{p.goals}</strong>
              </a>
            ))}
            {!results.length && (
              <p>Совпадений нет. Попробуй другую фамилию или страну.</p>
            )}
          </div>
        </div>
      </dialog>
    </>
  );
}
