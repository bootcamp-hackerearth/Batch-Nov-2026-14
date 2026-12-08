"""Assignment 2 - Numeric Types and Batch Fee Calculator.

Uses Decimal for money and demonstrates true and floor division.
"""

from decimal import Decimal, getcontext


def calculate_batch_fee(
    batch_size: int,
    rate: Decimal,
    discount_pct: Decimal = Decimal("0"),
) -> Decimal:
    """Calculate the total batch fee after an optional discount.

    Args:
        batch_size: Number of trainees.
        rate: Fee per trainee as a Decimal.
        discount_pct: Discount percentage from 0 to 100.

    Returns:
        Total fee after discount.

    Raises:
        ValueError: If batch_size is below 1 or discount is outside 0-100.
    """
    if batch_size < 1:
        raise ValueError("batch_size must be at least 1")
    if not Decimal("0") <= discount_pct <= Decimal("100"):
        raise ValueError("discount_pct must be between 0 and 100")

    total = Decimal(batch_size) * rate
    discount = total * discount_pct / Decimal("100")
    return total - discount


def split_fee(
    total: Decimal, num_parts: int
) -> tuple[Decimal, Decimal]:
    """Split a total amount into equal whole-unit parts and a remainder.

    Args:
        total: Total amount to split.
        num_parts: Number of parts.

    Returns:
        A tuple containing the amount per part and remainder.

    Raises:
        ValueError: If num_parts is below 1.
    """
    if num_parts < 1:
        raise ValueError("num_parts must be at least 1")

    amount_per_part = total // num_parts
    remainder = total % num_parts
    return amount_per_part, remainder


def format_inr(amount: Decimal) -> str:
    """Format a Decimal amount as Indian Rupees with two decimal places.

    Args:
        amount: Amount to format.

    Returns:
        Formatted INR string.
    """
    return f"₹{amount:,.2f}"


def show_division_behaviour() -> None:
    """Print true division and floor division for the required examples.

    Returns:
        None.
    """
    examples = [(7, 2), (7, 3), (-7, 2), (-7, 3), (100, 3)]

    print(f"{'Expression':<12}{'/':<15}{'//':<10}")
    print("-" * 37)

    for numerator, denominator in examples:
        print(
            f"{f'{numerator}/{denominator}':<12}"
            f"{numerator / denominator:<15.3f}"
            f"{numerator // denominator:<10}"
        )

    # Floor division moves towards negative infinity:
    # -7 // 2 is -4, and -7 // 3 is -3 (not -3 and -2).


def demonstrate_decimal_precision() -> None:
    """Show Decimal division at precision 5 and 50, then restore it.

    Returns:
        None.
    """
    original_precision = getcontext().prec
    try:
        getcontext().prec = 5
        print("Precision 5:", Decimal("1") / Decimal("7"))

        getcontext().prec = 50
        print("Precision 50:", Decimal("1") / Decimal("7"))
    finally:
        getcontext().prec = original_precision


def main() -> None:
    """Run all Assignment 2 calculations and demonstrations.

    Returns:
        None.
    """
    print("=== Batch Fee Calculator ===")
    fee = calculate_batch_fee(
        10, Decimal("1500"), Decimal("10")
    )
    print("Total fee:", format_inr(fee))

    split_result = split_fee(Decimal("13500"), 4)
    print("Split fee:", split_result)
    print("Formatted fee:", format_inr(Decimal("13500")))

    print("\n=== Division Behaviour ===")
    show_division_behaviour()

    print("\n=== Optional Stretch: Decimal Precision ===")
    print("Default precision:", getcontext().prec)
    demonstrate_decimal_precision()


if __name__ == "__main__":
    main()
