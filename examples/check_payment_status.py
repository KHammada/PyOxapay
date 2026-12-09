import asyncio
import sys

from oxapay import OxaPayClient, OxaPayError

MIN_ARGS = 2


async def check_payment_status(track_id: str) -> None:
    """Example of checking a payment's status."""
    # Replace with your actual API key
    merchant_api_key = "your_merchant_api_key"

    async with OxaPayClient(merchant_api_key=merchant_api_key) as client:
        try:
            # Get payment information
            payment = await client.get_payment_info(track_id)

            print(f"Payment {track_id} information:")
            print(f"Status: {payment.data.status}")
            print(f"Amount: {payment.data.amount} {payment.data.currency}")

            status = payment.data.status.lower()
            if status == "paid":
                print(f"Payment completed at: {payment.data.date}")
                for tx in payment.data.txs:
                    print(f"Transaction ID: {tx.get('tx_hash')}")
            elif status == "expired":
                print("Payment has expired")
            elif status in {"new", "waiting", "paying", "confirming"}:
                print("Payment is still in progress")

        except OxaPayError as e:
            print(f"API Error {e.code}: {e.message}")
        except Exception as e:
            print(f"Error checking payment: {e}")


if __name__ == "__main__":
    if len(sys.argv) < MIN_ARGS:
        print("Usage: python check_payment_status.py <track_id>")
        sys.exit(1)

    track_id = sys.argv[1]
    asyncio.run(check_payment_status(track_id))
