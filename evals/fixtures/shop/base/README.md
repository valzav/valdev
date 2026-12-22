# shop

The checkout of a small web shop. Amounts are integers in cents.

## Rules

- The subtotal is the sum of price times quantity over the lines of the cart.
- A coupon takes a percentage off the subtotal. The discount is rounded down to a whole cent. A coupon is valid up to and including its expiry time. An expired coupon refuses the checkout.
- Shipping costs 4.95. An order whose subtotal after the discount is 100.00 or more ships free.
- The customer's card is charged the total, once for each cart: the payment provider gets the cart's id as the idempotency key.
- An order is saved only after the provider accepts the charge. A declined card saves no order.

## Command line

`node dist/cli.js quote <cart.json>` prints the total of a cart, such as `Total: 24.95`. A cart file that is missing or is not JSON prints one line on standard error and exits with status 2.
