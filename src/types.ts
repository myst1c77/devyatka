export interface Source {
  label: string;
  url: string;
}
export interface Player {
  id: string;
  name: string;
  en: string;
  wiki: string;
  goals: number;
  clubGoals: number | null;
  countryGoals: number | null;
  country: string;
  asOf: string;
  sources: Source[];
  methodology?: string;
  clubBreakdown?: {
    club: string;
    goals: number;
    from: string | number | null;
    to: string | number | null;
  }[];
}
export interface ClubPeriod {
  name: string;
  en?: string;
  start: string | number;
  end: string | number | null;
  loan?: boolean;
  leagueApps?: number | null;
  leagueGoals?: number | null;
}
export interface CareerPhoto {
  src: string;
  credit: string;
  license: string;
  licenseUrl?: string;
  sourceUrl: string;
}
export interface Clip {
  title: string;
  url: string;
  club?: string;
  year?: number;
}
export interface Income {
  label: string;
  detail: string;
  sourceUrl: string;
  year?: string | number;
}
export interface Career {
  clubs: ClubPeriod[];
  position?: string;
  gallery?: (CareerPhoto & { club?: string; title?: string; year?: number })[];
  status: string;
  currentClub: string | null;
  asOf: string;
  source: Source;
  photo?: CareerPhoto | null;
  clips: Clip[];
  income: Income[];
}
export type Entry = Player & { rank: number; career: Career };
export interface IndexItem {
  id: string;
  name: string;
  en: string;
  country: string;
  goals: number;
  rank: number;
  thumb: string;
  status: string;
  team: string;
}
export const colors = [
  "#d7d9b8",
  "#dcab8e",
  "#c4ccd2",
  "#e0c399",
  "#bfcec7",
  "#d6bcc6",
  "#b8c4d1",
];
export const heroes = ["thierry-henry", "lionel-messi", "pele"];
export function paper(id: string) {
  let n = 0;
  for (const c of id) n += c.charCodeAt(0);
  return colors[n % colors.length];
}
export function norm(s: string) {
  return s
    .toLocaleLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replaceAll("ё", "е")
    .trim();
}
export function dateRu(value: string) {
  if (!value) return "";
  const d = new Date(value);
  return Number.isNaN(d.getTime())
    ? value
    : d.toLocaleDateString("ru-RU", {
        timeZone: "UTC",
        day: "numeric",
        month: "long",
        year: "numeric",
      });
}
