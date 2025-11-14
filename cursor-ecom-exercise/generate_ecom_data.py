import csv
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict


NUM_USERS = 200
NUM_PRODUCTS = 200
NUM_CATEGORIES = 12
NUM_ORDERS = 200
NUM_ORDER_ITEMS = 200


FIRST_NAMES = [
    "Aarav",
    "Meera",
    "Vivaan",
    "Diya",
    "Ishaan",
    "Saanvi",
    "Arjun",
    "Kavya",
    "Neil",
    "Riya",
]

LAST_NAMES = [
    "Patel",
    "Sharma",
    "Khan",
    "Singh",
    "Das",
    "Rao",
    "Iyer",
    "Nair",
    "Gupta",
    "Joshi",
]

CITIES = [
    "Mumbai",
    "Delhi",
    "Bengaluru",
    "Hyderabad",
    "Chennai",
    "Pune",
    "Kolkata",
    "Ahmedabad",
    "Jaipur",
    "Surat",
]

CATEGORY_NAMES = [
    "Electronics",
    "Home & Kitchen",
    "Fashion",
    "Beauty",
    "Sports",
    "Books",
    "Toys",
    "Automotive",
    "Garden",
    "Office Supplies",
    "Health",
    "Groceries",
]

PRODUCT_PREFIXES = [
    "Premium",
    "Eco",
    "Smart",
    "Classic",
    "Deluxe",
    "Compact",
    "Pro",
    "Lite",
    "Urban",
    "Vintage",
]

PRODUCT_ITEMS = [
    "Headphones",
    "Mixer",
    "Sneakers",
    "Moisturizer",
    "Cricket Bat",
    "Notebook",
    "Action Figure",
    "Car Vacuum",
    "Planter",
    "Desk Lamp",
    "Yoga Mat",
    "Gourmet Coffee",
]


def random_date(start: datetime, end: datetime) -> datetime:
    delta = end - start
    random_seconds = random.randint(0, int(delta.total_seconds()))
    return start + timedelta(seconds=random_seconds)


def slugify(value: str) -> str:
    return value.lower().replace(" ", ".")


def generate_categories() -> List[Dict]:
    categories = []
    for idx in range(1, NUM_CATEGORIES + 1):
        categories.append(
            {
                "category_id": idx,
                "category_name": CATEGORY_NAMES[(idx - 1) % len(CATEGORY_NAMES)],
            }
        )
    return categories


def generate_users() -> List[Dict]:
    users = []
    now = datetime.now()
    start_date = now - timedelta(days=730)
    for user_id in range(1, NUM_USERS + 1):
        first_name = random.choice(FIRST_NAMES)
        last_name = random.choice(LAST_NAMES)
        name = f"{first_name} {last_name}"
        signup = random_date(start_date, now - timedelta(days=1))
        email = f"{slugify(first_name)}.{slugify(last_name)}{user_id}@example.com"
        users.append(
            {
                "user_id": user_id,
                "name": name,
                "email": email,
                "signup_date": signup.strftime("%Y-%m-%d"),
                "city": random.choice(CITIES),
                "signup_datetime": signup,
            }
        )
    return users


def generate_products(categories: List[Dict]) -> List[Dict]:
    products = []
    for product_id in range(1, NUM_PRODUCTS + 1):
        category = random.choice(categories)
        name = f"{random.choice(PRODUCT_PREFIXES)} {random.choice(PRODUCT_ITEMS)}"
        price = round(random.uniform(5, 750), 2)
        stock = random.randint(0, 500)
        products.append(
            {
                "product_id": product_id,
                "name": name,
                "category_id": category["category_id"],
                "price": price,
                "stock": stock,
            }
        )
    return products


def generate_orders(users: List[Dict]) -> List[Dict]:
    orders = []
    now = datetime.now()
    for order_id in range(1, NUM_ORDERS + 1):
        user = random.choice(users)
        signup_dt = user["signup_datetime"]
        order_date = random_date(signup_dt, now)
        orders.append(
            {
                "order_id": order_id,
                "user_id": user["user_id"],
                "order_date": order_date,
                "total_amount": 0.0,
            }
        )
    return orders


def generate_order_items(orders: List[Dict], products: List[Dict]) -> List[Dict]:
    items = []
    totals = {order["order_id"]: 0.0 for order in orders}

    for order_item_id in range(1, NUM_ORDER_ITEMS + 1):
        order = random.choice(orders)
        product = random.choice(products)
        quantity = random.randint(1, 5)
        price_variation = random.uniform(0.9, 1.1)
        unit_price = round(product["price"] * price_variation, 2)
        line_total = unit_price * quantity
        totals[order["order_id"]] += line_total

        items.append(
            {
                "order_item_id": order_item_id,
                "order_id": order["order_id"],
                "product_id": product["product_id"],
                "quantity": quantity,
                "unit_price": unit_price,
            }
        )

    for order in orders:
        order["total_amount"] = round(totals[order["order_id"]], 2)

    return items


def write_csv(path: Path, fieldnames: List[str], rows: List[Dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            clean_row = {k: v for k, v in row.items() if k in fieldnames}
            writer.writerow(clean_row)


def main() -> None:
    random.seed(42)
    output_dir = Path(__file__).resolve().parent

    categories = generate_categories()
    users = generate_users()
    products = generate_products(categories)
    orders = generate_orders(users)
    order_items = generate_order_items(orders, products)

    write_csv(
        output_dir / "categories.csv",
        ["category_id", "category_name"],
        categories,
    )
    write_csv(
        output_dir / "users.csv",
        ["user_id", "name", "email", "signup_date", "city"],
        users,
    )
    write_csv(
        output_dir / "products.csv",
        ["product_id", "name", "category_id", "price", "stock"],
        products,
    )
    write_csv(
        output_dir / "orders.csv",
        ["order_id", "user_id", "order_date", "total_amount"],
        [
            {
                "order_id": order["order_id"],
                "user_id": order["user_id"],
                "order_date": order["order_date"].strftime("%Y-%m-%d"),
                "total_amount": order["total_amount"],
            }
            for order in orders
        ],
    )
    write_csv(
        output_dir / "order_items.csv",
        ["order_item_id", "order_id", "product_id", "quantity", "unit_price"],
        order_items,
    )

    print(f"Synthetic data generated in {output_dir}")


if __name__ == "__main__":
    main()
