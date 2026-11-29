/**
 * Compares dotted version strings ("v" prefix optional, e.g. "v0.2.1" vs "0.2.0").
 * Returns a positive number if a > b, negative if a < b, 0 if equal.
 * A prerelease suffix ("-rc1") sorts below the plain release.
 */
export const compareVersions = (a: string, b: string): number => {
  const [coreA, preA] = a.replace(/^v/i, "").split("-", 2);
  const [coreB, preB] = b.replace(/^v/i, "").split("-", 2);
  const partsA = coreA.split(".");
  const partsB = coreB.split(".");
  const length = Math.max(partsA.length, partsB.length);
  for (let i = 0; i < length; i += 1) {
    const numA = Number(partsA[i] ?? 0) || 0;
    const numB = Number(partsB[i] ?? 0) || 0;
    if (numA !== numB) return numA - numB;
  }
  // Equal cores: a release outranks its own prereleases ("0.2.0-rc1" < "0.2.0").
  if (!preA && preB) return 1;
  if (preA && !preB) return -1;
  return (preA ?? "").localeCompare(preB ?? "");
};
