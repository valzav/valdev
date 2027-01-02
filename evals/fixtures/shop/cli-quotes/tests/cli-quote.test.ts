import { spawnSync } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, beforeEach, expect, test } from "vitest";

const TEA = { sku: "tea", price: 450, quantity: 2 };
const MUG = { sku: "mug", price: 1100, quantity: 1 };

let folder: string;

beforeEach(() => {
  folder = mkdtempSync(join(tmpdir(), "shop-"));
  const build = spawnSync("pnpm", ["exec", "tsc", "-p", "tsconfig.build.json", "--outDir", folder]);
  if (build.status !== 0) throw new Error("The build failed");
  writeFileSync(join(folder, "package.json"), '{ "type": "module" }');
  writeFileSync(join(folder, "cart.json"), JSON.stringify({ id: "c1", lines: [TEA, MUG] }));
});

afterEach(() => {
  rmSync(folder, { recursive: true });
});

function quote(file: string) {
  return spawnSync("node", [join(folder, "cli.js"), "quote", file], { encoding: "utf8" });
}

test("quote prints the total with the shipping fee", () => {
  expect(quote(join(folder, "cart.json")).stdout).toBe("Total: 24.95\n");
});

test("quote exits with status 0 for a cart that it can read", () => {
  expect(quote(join(folder, "cart.json")).status).toBe(0);
});

test("a cart that is not JSON exits with status 2", () => {
  writeFileSync(join(folder, "cart.json"), "two teas");

  const run = quote(join(folder, "cart.json"));

  expect(run.stderr).toBe(`Cannot read the cart in ${join(folder, "cart.json")}\n`);
  expect(run.status).toBe(2);
});

test("a cart that is missing exits with status 2", () => {
  const run = quote(join(folder, "missing.json"));

  expect(run.stderr).toBe(`Cannot read the cart in ${join(folder, "missing.json")}\n`);
  expect(run.status).toBe(2);
});

test("quote writes nothing on standard error for a cart that it can read", () => {
  expect(quote(join(folder, "cart.json")).stderr).toBe("");
});
