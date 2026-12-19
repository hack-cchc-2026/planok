import { POSITION_TIMEOUT_MS } from "./audit-constants";

export interface Position {
  lat: number;
  lon: number;
}

export function readPosition(): Promise<Position | null> {
  if (typeof navigator === "undefined" || !navigator.geolocation)
    return Promise.resolve(null);

  return new Promise((resolve) => {
    navigator.geolocation.getCurrentPosition(
      (position) =>
        resolve({ lat: position.coords.latitude, lon: position.coords.longitude }),
      () => resolve(null),
      { enableHighAccuracy: true, timeout: POSITION_TIMEOUT_MS, maximumAge: 0 },
    );
  });
}
