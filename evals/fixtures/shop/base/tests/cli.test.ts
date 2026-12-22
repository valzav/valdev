import { spawnSync } from "node:child_process";
import { expect, test } from "vitest";

test("a call without a command prints the usage and exits with status 1", () => {
  const run = spawnSync("node", ["dist/cli.js"], { encoding: "utf8" });

  expect(run.stderr).toBe("Usage: quote <cart.json>\n");
  expect(run.status).toBe(1);
});
