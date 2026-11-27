import { sitePath } from "../site-path";
import type { Metadata } from "next";
import { index } from "../archive";
import Header, { Brand } from "../components/Header";
import "./globals.css";
export const metadata: Metadata = {
  title: { default: "Девятка — Атлас бомбардиров", template: "%s · Девятка" },
  description:
    "Сто футболистов в истории игры. Рейтинг по голам, клубные эпохи и коллекционные 3D-фигурки.",
  icons: sitePath("/favicon.svg"),
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ru">
      <body>
        <a href="#content" className="skip">
          К содержанию
        </a>
        <Header items={index} />
        <main id="content">{children}</main>
        <footer className="wrap">
          <Brand />
          <span>Футбольный альманах</span>
          <a href={sitePath("/about/")}>Источники и методика</a>
        </footer>
      </body>
    </html>
  );
}
