import { entries } from "../../../archive";
import Profile from "../../../components/Profile";
import { notFound } from "next/navigation";
export function generateStaticParams() {
  return entries.map((p) => ({ id: p.id }));
}
export const dynamicParams = false;
export async function generateMetadata({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const player = entries.find((x) => x.id === id);
  return {
    title: player?.name,
    description: player
      ? player.name +
        " — " +
        player.goals +
        " голов, история клубов и коллекционная 3D-фигурка."
      : undefined,
  };
}
export default async function PlayerPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const i = entries.findIndex((p) => p.id === id);
  if (i < 0) return notFound();
  const adjacent = (j: number) =>
    entries[j] ? { id: entries[j].id, name: entries[j].name } : null;
  return (
    <Profile p={entries[i]} previous={adjacent(i - 1)} next={adjacent(i + 1)} />
  );
}
