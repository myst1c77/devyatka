// GitHub serves project sites below the repository name; local builds use "/".
export function sitePath(path: string) {
  return (process.env.NEXT_PUBLIC_BASE_PATH || "") + path;
}
