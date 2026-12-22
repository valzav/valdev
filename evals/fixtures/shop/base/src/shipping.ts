const FEE = 495;
const FREE_FROM = 10_000;

export function shippingFee(amount: number): number {
  return amount >= FREE_FROM ? 0 : FEE;
}
