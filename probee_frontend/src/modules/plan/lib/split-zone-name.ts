export function splitZoneName(name: string): string[] {
  const words = name.split(" ");

  if (words.length < 2)
    return [name];

  const middleIndex = Math.ceil(words.length / 2);

  return [words.slice(0, middleIndex).join(" "), words.slice(middleIndex).join(" ")];
}
