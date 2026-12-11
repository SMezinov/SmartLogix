from database.connection import read_query
from models.product import Product


def get_products() -> list[Product]:
    results = read_query('''SELECT product_id, sku, name, description, is_active
        FROM products
        WHERE is_active = ?
        ORDER BY sku;''',
                         (True,)
                         )

    products = []
    for product_id, sku, name, description, is_active in results:
        product = Product(
            product_id=product_id,
            sku=sku,
            name=name,
            description=description,
            is_active=is_active
        )
        products.append(product)

    return products
