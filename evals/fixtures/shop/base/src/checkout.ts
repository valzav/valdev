import { type Coupon, discounted, type Line, subtotal } from "./pricing.js";
import { shippingFee } from "./shipping.js";

export interface Cart {
  id: string;
  lines: Line[];
  coupon?: Coupon;
}

export interface Order {
  cartId: string;
  total: number;
}

export interface Payments {
  charge(request: { amount: number; idempotencyKey: string }): Promise<{ accepted: boolean }>;
}

export interface Orders {
  save(order: Order): Promise<void>;
}

export type Result = { status: "paid"; order: Order } | { status: "declined" };

export function cartTotal(cart: Cart, now: number): number {
  const amount = discounted(subtotal(cart.lines), cart.coupon, now);
  return amount + shippingFee(amount);
}

export async function checkout(
  cart: Cart,
  payments: Payments,
  orders: Orders,
  now: number,
): Promise<Result> {
  const total = cartTotal(cart, now);
  const { accepted } = await payments.charge({ amount: total, idempotencyKey: cart.id });
  if (!accepted) return { status: "declined" };
  const order = { cartId: cart.id, total };
  await orders.save(order);
  return { status: "paid", order };
}
