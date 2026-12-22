import { readFileSync } from "node:fs";
import { type Cart, cartTotal } from "./checkout.js";

const [command, file] = process.argv.slice(2);

if (command === "quote" && file) {
  quote(file);
} else {
  console.error("Usage: quote <cart.json>");
  process.exitCode = 1;
}

function quote(path: string): void {
  let cart: Cart;
  try {
    cart = JSON.parse(readFileSync(path, "utf8"));
  } catch {
    console.error(`Cannot read the cart in ${path}`);
    process.exitCode = 2;
    return;
  }
  console.log(`Total: ${(cartTotal(cart, Date.now()) / 100).toFixed(2)}`);
}
