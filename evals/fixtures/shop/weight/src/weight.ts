export const parcelWeight = (grams: number[]): number => grams.reduce((sum, g) => sum + g, 0);
