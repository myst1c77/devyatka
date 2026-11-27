export default function Icon({
  name,
  size = 18,
}: {
  name: string;
  size?: number;
}) {
  const shapes: Record<string, React.ReactNode> = {
    search: (
      <>
        <circle cx="10.5" cy="10.5" r="6.3" />
        <path d="m16 16 5 5" />
      </>
    ),
    cube: (
      <>
        <path d="m12 2 9 5.2v9.6L12 22l-9-5.2V7.2zM3 7l9 5 9-5M12 12v10" />
      </>
    ),
    left: <path d="m14.5 5-7 7 7 7" />,
    right: <path d="m9.5 5 7 7-7 7" />,
    down: <path d="m5 9 7 7 7-7" />,
    close: <path d="m5 5 14 14M19 5 5 19" />,
    menu: <path d="M3 6h18M3 12h18M3 18h18" />,
    list: (
      <>
        <path d="M8 5h13M8 12h13M8 19h13" />
        <circle cx="3" cy="5" r=".7" />
        <circle cx="3" cy="12" r=".7" />
        <circle cx="3" cy="19" r=".7" />
      </>
    ),
    globe: (
      <>
        <circle cx="12" cy="12" r="9" />
        <ellipse cx="12" cy="12" rx="4" ry="9" />
        <path d="M3 12h18" />
      </>
    ),
    play: <path d="m8 4 12 8-12 8z" />,
    link: <path d="M14 3h7v7M21 3l-11 11M10 5H4v15h15v-6" />,
    info: (
      <>
        <circle cx="12" cy="12" r="9" />
        <path d="M12 11v6M12 7v1" />
      </>
    ),
  };
  return (
    <svg
      aria-hidden="true"
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.65"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      {shapes[name]}
    </svg>
  );
}
