interface Size {
  width: number;
  height: number;
}

export function calculateTargetSize(
  width: number,
  height: number,
  maxSide: number,
): Size {
  const longestSide = Math.max(width, height);

  if (longestSide <= maxSide)
    return { width, height };

  const scale = maxSide / longestSide;

  return {
    width: Math.max(1, Math.round(width * scale)),
    height: Math.max(1, Math.round(height * scale)),
  };
}
