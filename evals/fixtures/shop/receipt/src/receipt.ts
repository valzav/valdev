export const receiptNumber = (order: number): string => `R-${String(order).padStart(6, "0")}`;
