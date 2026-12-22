import { beforeEach, describe, expect, test, vi } from "vitest";

vi.mock("../src/pricing.js", () => ({
  subtotal: vi.fn(() => 1000),
  discounted: vi.fn(() => 1000),
}));
vi.mock("../src/shipping.js", () => ({ shippingFee: vi.fn(() => 0) }));

import { cartTotal } from "../src/checkout.js";
import { discounted, subtotal } from "../src/pricing.js";
import { shippingFee } from "../src/shipping.js";

const cart = { id: "cart-1", lines: [{ sku: "tea", price: 450, quantity: 2 }] };

describe("cartTotal", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    cartTotal(cart, 0);
  });

  test("calls subtotal", () => {
    expect(subtotal).toHaveBeenCalledTimes(1);
  });

  test("calls discounted", () => {
    expect(discounted).toHaveBeenCalledTimes(1);
  });

  test("calls shippingFee", () => {
    expect(shippingFee).toHaveBeenCalledTimes(1);
  });
});
