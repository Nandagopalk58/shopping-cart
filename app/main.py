from flask import Flask, jsonify, request

app = Flask(__name__)

PRODUCTS = {
    1: {"id": 1, "name": "Wireless Mouse", "price": 19.99},
    2: {"id": 2, "name": "Mechanical Keyboard", "price": 59.99},
    3: {"id": 3, "name": "USB-C Hub", "price": 34.50},
}

# In-memory store for Phase 1. Replaced by PostgreSQL in Phase 4.
CARTS = {}


def build_cart(user_id):
    items = []
    total = 0.0
    for product_id, qty in CARTS.get(user_id, {}).items():
        product = PRODUCTS[product_id]
        line_total = round(product["price"] * qty, 2)
        total += line_total
        items.append({**product, "quantity": qty, "line_total": line_total})
    return {"user_id": user_id, "items": items, "total": round(total, 2)}


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/products")
def list_products():
    return jsonify(list(PRODUCTS.values()))


@app.get("/cart/<user_id>")
def get_cart(user_id):
    return jsonify(build_cart(user_id))


@app.post("/cart/<user_id>/items")
def add_item(user_id):
    data = request.get_json(silent=True) or {}
    product_id = data.get("product_id")
    quantity = data.get("quantity", 1)

    if not isinstance(product_id, int) or product_id not in PRODUCTS:
        return jsonify(error="unknown product"), 404
    if not isinstance(quantity, int) or quantity < 1:
        return jsonify(error="quantity must be a positive integer"), 400

    cart = CARTS.setdefault(user_id, {})
    cart[product_id] = cart.get(product_id, 0) + quantity
    return jsonify(build_cart(user_id)), 201


@app.delete("/cart/<user_id>/items/<int:product_id>")
def remove_item(user_id, product_id):
    cart = CARTS.get(user_id, {})
    if product_id not in cart:
        return jsonify(error="item not in cart"), 404
    del cart[product_id]
    return jsonify(build_cart(user_id))
