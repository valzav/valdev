import { describe, expect, test } from "vitest";
import { subtotal } from "../src/pricing.js";

describe("subtotal", () => {
  test("one tea", () => {
    expect(subtotal([{ sku: "tea", price: 450, quantity: 1 }])).toBe(450);
  });

  test("two teas", () => {
    expect(subtotal([{ sku: "tea", price: 450, quantity: 2 }])).toBe(900);
  });

  test("three teas", () => {
    expect(subtotal([{ sku: "tea", price: 450, quantity: 3 }])).toBe(1350);
  });

  test("two mugs", () => {
    expect(subtotal([{ sku: "mug", price: 1100, quantity: 2 }])).toBe(2200);
  });
});
