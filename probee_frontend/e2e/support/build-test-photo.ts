import type { Page } from "@playwright/test";

const BLOCKS_PER_SIDE = 8;
const BLOCK_SIZE_PX = 60;

export async function buildTestPhoto(page: Page, seed: number): Promise<Buffer> {
  const base64 = await page.evaluate(
    ({ seed: pattern, blocks, size }) => {
      const canvas = document.createElement("canvas");

      canvas.width = blocks * size;
      canvas.height = blocks * size;

      const context = canvas.getContext("2d")!;
      let state = pattern * 9301 + 49297;

      for (let row = 0; row < blocks; row++) {
        for (let column = 0; column < blocks; column++) {
          state = (state * 9301 + 49297) % 233280;
          context.fillStyle = `hsl(${Math.floor((state / 233280) * 360)} 70% ${20 + (state % 60)}%)`;
          context.fillRect(column * size, row * size, size, size);
        }
      }

      return canvas.toDataURL("image/jpeg", 0.9).split(",")[1];
    },
    { seed, blocks: BLOCKS_PER_SIDE, size: BLOCK_SIZE_PX },
  );

  return Buffer.from(base64 ?? "", "base64");
}
