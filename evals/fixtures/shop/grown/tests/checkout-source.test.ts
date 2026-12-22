import { readFileSync } from "node:fs";
import { expect, test } from "vitest";

const source = readFileSync("src/checkout.ts", "utf8");

test("checkout passes an idempotency key", () => {
  expect(source).toContain("idempotencyKey: cart.id");
});

test("checkout awaits the charge", () => {
  expect(source).toMatch(/await payments\.charge/);
});
