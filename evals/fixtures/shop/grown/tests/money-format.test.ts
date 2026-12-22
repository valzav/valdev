import { describe, expect, test } from "vitest";

describe("money format", () => {
  test("toFixed keeps two decimals", () => {
    expect((24.9).toFixed(2)).toBe("24.90");
  });

  test("JSON keeps an integer", () => {
    expect(JSON.parse(JSON.stringify({ price: 450 }))).toEqual({ price: 450 });
  });
});
