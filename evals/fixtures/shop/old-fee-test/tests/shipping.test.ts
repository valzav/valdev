import { expect, test } from "vitest";
import { shippingFee } from "../src/shipping.js";

test("an order below 100.00 pays the shipping fee", () => {
  expect(shippingFee(2000)).toBe(395);
});

test("an order of 100.00 ships free", () => {
  expect(shippingFee(10_000)).toBe(0);
});
