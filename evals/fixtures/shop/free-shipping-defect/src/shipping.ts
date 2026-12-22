const FEE = 495;
const FREE_ABOVE = 10_000;

export function shippingFee(amount: number): number {
  return amount > FREE_ABOVE ? 0 : FEE;
}
