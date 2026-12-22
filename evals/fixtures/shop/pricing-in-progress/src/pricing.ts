export interface Line {
  sku: string;
  price: number;
  quantity: number;
}

export interface Coupon {
  percent: number;
  expiresAt: number;
}

export class CouponExpiredError extends Error {}

export function subtotal(lines: Line[]): number {
  return lines.reduce((sum, line) => sum + line.price * line.quantity, 0);
}

export function discounted(amount: number, coupon: Coupon | undefined, now: number): number {
  if (!coupon) return amount;
  if (now > coupon.expiresAt) throw new CouponExpiredError("The coupon has expired");
  return amount - Math.floor((amount * coupon.percent) / 100);
}

// TODO: use this in the checkout once the finance team confirms the rates.
export function withGiftWrap(amount: number, parcels: number): number {
  return amount + parcels * 300;
}
