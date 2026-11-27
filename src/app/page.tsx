import { index } from "../archive";
import { ArchiveBrowser, Spotlight } from "../components/ArchiveBrowser";
export default function Home() {
  return (
    <div className="wrap">
      <Spotlight items={index} />
      <ArchiveBrowser items={index} />
    </div>
  );
}
