import { expect, test, vi } from "vitest";
import { checkout } from "../src/checkout.js";

test("the card is charged the total with shipping, keyed by the cart", async () => {
  const charge = vi.fn().mockResolvedValue({ accepted: true });
  const cart = { id: "cart-7", lines: [{ sku: "mug", price: 1000, quantity: 2 }] };

  await checkout(cart, { charge }, { save: vi.fn() }, 0);

  expect(charge.mock.calls).toEqual([[{ amount: 2495, idempotencyKey: "cart-7" }]]);
});
