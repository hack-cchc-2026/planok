import { formatDecimal } from "../format";

const METERS_PER_KILOMETER = 1000;

export function formatDistance(meters: number): string {
  if (meters < METERS_PER_KILOMETER)
    return `${Math.round(meters)} m`;

  return `${formatDecimal(meters / METERS_PER_KILOMETER)} km`;
}
