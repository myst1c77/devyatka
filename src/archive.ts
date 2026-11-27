import snapshot from "./generated/archive.json";
import type { Entry, IndexItem } from "./types";
export const entries = snapshot as unknown as Entry[];
export const index: IndexItem[] = entries.map((p) => ({
  id: p.id,
  name: p.name,
  en: p.en,
  country: p.country,
  goals: p.goals,
  rank: p.rank,
  status: p.career.status,
  thumb: p.career.photo?.src || "",
  team: p.career.currentClub || "",
}));
