"use client";

import { sitePath } from "../site-path";
import { useEffect, useRef, useState } from "react";
import styles from "./FigureViewer.module.css";

type Orbit = { theta: number; phi: number; radius: number };
type ModelElement = HTMLElement & {
  cameraOrbit: string;
  getCameraOrbit: () => Orbit;
  jumpCameraToGoal: () => void;
};
type Props = {
  id: string;
  name: string;
  poster?: string;
  className?: string;
  autoOpen?: boolean;
  onClose?: () => void;
};

const initialOrbit = "15deg 80deg auto";
let library: Promise<void> | undefined;

function loadViewer() {
  if (customElements.get("model-viewer")) return Promise.resolve();
  if (!library) {
    library = new Promise<void>((resolve, reject) => {
      const script = document.createElement("script");
      script.type = "module";
      script.src = sitePath("/vendor/model-viewer-4.2.0.min.js");
      script.onload = () =>
        customElements.whenDefined("model-viewer").then(() => resolve());
      script.onerror = () => {
        script.remove();
        library = undefined;
        reject(new Error("Viewer could not be loaded"));
      };
      document.head.appendChild(script);
    });
  }
  return library;
}

export default function FigureViewer(props: Props) {
  return <Figure key={props.id} {...props} />;
}

function Figure({
  id,
  name,
  poster = `/figures/${id}.webp`,
  className,
  autoOpen = false,
  onClose,
}: Props) {
  const host = useRef<HTMLDivElement>(null);
  const model = useRef<ModelElement | null>(null);
  const [open, setOpen] = useState(autoOpen);
  const [attempt, setAttempt] = useState(0);
  const [state, setState] = useState<"loading" | "ready" | "error">("loading");

  useEffect(() => {
    if (!open) return;
    let disposed = false;
    let element: ModelElement | undefined;
    let deadline: ReturnType<typeof setTimeout>;
    const loaded = () => {
      clearTimeout(deadline);
      if (!disposed) setState("ready");
    };
    const failed = () => {
      clearTimeout(deadline);
      if (!disposed) setState("error");
    };
    deadline = setTimeout(failed, 35000);
    setState("loading");
    loadViewer()
      .then(() => {
        if (disposed || !host.current) return;
        element = document.createElement("model-viewer") as ModelElement;
        const attrs: Record<string, string> = {
          alt: `Коллекционная 3D-фигурка футболиста ${name}. Стрелки поворачивают модель.`,
          "camera-controls": "",
          "camera-orbit": initialOrbit,
          "min-camera-orbit": "auto 18deg 48%",
          "max-camera-orbit": "auto 113deg 170%",
          "field-of-view": "27deg",
          "disable-pan": "",
          "touch-action": "pan-y",
          "interaction-prompt": "none",
          "shadow-intensity": "0.35",
          exposure: "0.86",
          loading: "eager",
          reveal: "auto",
        };
        for (const [key, value] of Object.entries(attrs))
          element.setAttribute(key, value);
        element.addEventListener("load", loaded);
        element.addEventListener("error", failed);
        model.current = element;
        host.current.replaceChildren(element);
        element.setAttribute("src", sitePath(`/models/${encodeURIComponent(id)}.glb`));
      })
      .catch(failed);
    return () => {
      disposed = true;
      clearTimeout(deadline);
      element?.removeEventListener("load", loaded);
      element?.removeEventListener("error", failed);
      element?.remove();
      model.current = null;
    };
  }, [id, open, attempt, name]);

  function turn(direction: number) {
    const viewer = model.current;
    if (!viewer) return;
    const { theta, phi, radius } = viewer.getCameraOrbit();
    viewer.cameraOrbit = `${theta + (direction * Math.PI) / 6}rad ${phi}rad ${radius}m`;
  }
  function close() {
    setOpen(false);
    setState("loading");
    onClose?.();
  }
  const ready = open && state === "ready";
  return (
    <div
      className={[styles.figure, className].filter(Boolean).join(" ")}
      data-viewer={ready ? "ready" : open ? state : "poster"}
    >
      {!ready && (
        <img
          className={styles.poster}
          src={sitePath(poster)}
          alt={`Коллекционная фигурка — ${name}`}
        />
      )}
      <div className={styles.stage} ref={host} aria-hidden={!ready} />
      {open && !ready && (
        <span className={styles.status} role="status">
          {state === "error"
            ? "3D недоступно на этом устройстве"
            : "Загрузка фигурки…"}
        </span>
      )}
      {open && (!autoOpen || onClose) && (
        <button
          className={styles.close}
          onClick={close}
          aria-label="Закрыть 3D и вернуться к постеру"
        >
          Закрыть 3D
        </button>
      )}
      {!open && (
        <button className={styles.launch} onClick={() => setOpen(true)}>
          Смотреть в 3D
        </button>
      )}
      {open && state === "error" && (
        <button
          className={styles.launch}
          onClick={() => setAttempt((x) => x + 1)}
        >
          Повторить
        </button>
      )}
      {ready && (
        <div className={styles.controls} aria-label="Управление фигуркой">
          <button
            onClick={() => turn(-1)}
            aria-label="Повернуть влево на 30 градусов"
          >
            Влево
          </button>
          <button
            onClick={() => {
              if (model.current) model.current.cameraOrbit = initialOrbit;
            }}
          >
            Сброс
          </button>
          <button
            onClick={() => turn(1)}
            aria-label="Повернуть вправо на 30 градусов"
          >
            Вправо
          </button>
        </div>
      )}
    </div>
  );
}
