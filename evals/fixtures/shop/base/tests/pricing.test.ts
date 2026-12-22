import { expect, test } from "vitest";
import { CouponExpiredError, discounted, subtotal } from "../src/pricing.js";

const NOW = Date.UTC(2026, 10, 1);

test("the subtotal multiplies each price by its quantity", () => {
  const lines = [
    { sku: "tea", price: 450, quantity: 2 },
    { sku: "mug", price: 1100, quantity: 1 },
  ];

  expect(subtotal(lines)).toBe(2000);
});

test("a discount is rounded down to a whole cent", () => {
  expect(discounted(999, { percent: 15, expiresAt: NOW }, NOW)).toBe(850);
});

test("an expired coupon is refused", () => {
  expect(() => discounted(1000, { percent: 10, expiresAt: NOW - 1 }, NOW)).toThrow(
    CouponExpiredError,
  );
});
