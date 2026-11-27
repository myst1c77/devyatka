import { index } from "../../archive";
import { ArchiveBrowser } from "../../components/ArchiveBrowser";
export const metadata = { title: "Коллекция 3D" };
export default function Collection() {
  return (
    <div className="wrap collection">
      <ArchiveBrowser items={index} collection />
    </div>
  );
}
