"""Insert the initial Ya-Da catalog without duplicating existing products."""

from app.db import get_db_connection, init_db


# Each item: title, description, price_cents, category, image_path.
PRODUCTS = [
    ("The Structured Camel Coat", "100% recycled wool", 52000, "clothing",
     "assets/products/clothing/camel-wool-coat.webp"),
    ("The Burgundy Belted Coat", "Brushed wool, tonal buttons", 48000, "clothing",
     "assets/products/clothing/burgundy-wool-coat-elegance.webp"),
    ("The Burgundy Studio Coat", "Long line, wide lapels", 49500, "clothing",
     "assets/products/clothing/burgundy-coat-in-minimal-studio.webp"),
    ("The Tailored Beige Blazer", "Single button, flap pockets", 32000, "clothing",
     "assets/products/clothing/tailored-beige-blazer.webp"),
    ("The Fluid Cable Cardigan", "Organic undyed wool", 26500, "clothing",
     "assets/products/clothing/cream-knit-cardigan.webp"),
    ("The Raw Cable Knit", "Undyed wool, hand-finished", 22000, "clothing",
     "assets/products/clothing/cream-cable-knit-sweater.webp"),
    ("The Chocolate Turtleneck", "Ribbed knit, relaxed fit", 19500, "clothing",
     "assets/products/clothing/chocolate-turtleneck-sweater.webp"),
    ("The Ivory Wide-Leg Trousers", "High waist, pressed pleats", 17500, "clothing",
     "assets/products/clothing/ivory-wide-leg-trousers.webp"),
    ("The Satin Peplum Blouse", "Burgundy satin, tie waist", 16500, "clothing",
     "assets/products/clothing/burgundy-satin-peplum-blouse-display.webp"),
    ("The Classic White Shirt", "Open collar, curved hem", 12000, "clothing",
     "assets/products/clothing/classic-white-shirt.webp"),
    ("Classic Leather Handbag", "Dark brown leather, gold clasp", 5900, "accessories",
     "assets/products/accessories/classic-leather-handbag-advertisement.webp"),
    ("The Cognac Leather Bag", "Cognac leather, square buckle", 9500, "accessories",
     "assets/products/accessories/cognac-leather-bag.webp"),
    ("The Ivory Scarf Handbag", "Ivory leather, silk scarf", 11000, "accessories",
     "assets/products/accessories/elegant-ivory-handbag-with-silk-scarf.webp"),
    ("The Cream Leather Loafers", "Cream leather, gold hardware", 15500, "accessories",
     "assets/products/accessories/cream-leather-loafers.webp"),
    ("The Beige Cashmere Scarf", "Cashmere, fringed ends", 14000, "accessories",
     "assets/products/accessories/beige-cashmere-scarf.webp"),
    ("The Botanical Silk Scarf", "Printed silk, burgundy border", 11500, "accessories",
     "assets/products/accessories/botanical-burgundy-silk-scarf-still-life.webp"),
    ("The Monolith Vase", "Matte stoneware", 9500, "home",
     "assets/products/home/ceramic-flower-vase.webp"),
    ("The Spiral Blossom Vase", "Glazed ceramic, spiral relief", 7800, "home",
     "assets/products/home/ivory-blossom-vase-still-life.webp"),
    ("The Gold Hourglass", "Gold frame, marble base", 8500, "home",
     "assets/products/home/elegant-gold-hourglass-still-life.webp"),
    ("The Ribbed Amber Candle", "Soy & beeswax blend", 4800, "home",
     "assets/products/home/warm-ribbed-candle-still-life.webp"),
    ("The Olive Branch Mug", "Fluted ceramic, painted branches", 3200, "home",
     "assets/products/home/fluted-olive-branch-ceramic-mug.webp"),
]


def seed_products() -> tuple[int, int]:
    init_db()
    connection = get_db_connection()

    try:
        with connection:
            changes_before = connection.total_changes
            connection.executemany(
                """
                INSERT INTO products (
                    title, description, price_cents,
                    category, image_path
                )
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(image_path) DO NOTHING
                """,
                PRODUCTS,
            )
            added = connection.total_changes - changes_before

        total = connection.execute(
            "SELECT COUNT(*) FROM products"
        ).fetchone()[0]

        return added, total

    finally:
        connection.close()


if __name__ == "__main__":
    added, total = seed_products()
    print(f"Seed complete. Added: {added}, total: {total}.")
