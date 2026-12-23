from flask import Flask, jsonify, request
from prometheus_flask_exporter import PrometheusMetrics
from sqlalchemy import select, text

from app.db import CartItem, SessionLocal, init_db

app = Flask(__name__)
metrics = PrometheusMetrics(app, group_by="url_rule")

PRODUCTS = {
    1: {"id": 1, "name": "Wireless Mouse", "price": 19.99},
    2: {"id": 2, "name": "Mechanical Keyboard", "price": 59.99},
    3: {"id": 3, "name": "USB-C Hub", "price": 34.50},
}

init_db()


def build_cart(session, user_id):
    rows = session.scalars(
        select(CartItem)
        .where(CartItem.user_id == user_id)
        .order_by(CartItem.product_id)
    ).all()
    items = []
    total = 0.0
    for row in rows:
        product = PRODUCTS[row.product_id]
        line_total = round(product["price"] * row.quantity, 2)
        total += line_total
        items.append({**product, "quantity": row.quantity, "line_total": line_total})
    return {"user_id": user_id, "items": items, "total": round(total, 2)}


@app.get("/")
def dashboard():
    return app.send_static_file("index.html")


@app.get("/health")
def health():
    try:
        with SessionLocal() as session:
            session.execute(text("SELECT 1"))
    except Exception:
        return jsonify(status="unhealthy", database="down"), 503
    return jsonify(status="ok", database="up")


@app.get("/products")
def list_products():
    return jsonify(list(PRODUCTS.values()))


@app.get("/cart/<user_id>")
def get_cart(user_id):
    with SessionLocal() as session:
        return jsonify(build_cart(session, user_id))


@app.post("/cart/<user_id>/items")
def add_item(user_id):
    data = request.get_json(silent=True) or {}
    product_id = data.get("product_id")
    quantity = data.get("quantity", 1)

    if len(user_id) > 64:
        return jsonify(error="user id too long"), 400
    if not isinstance(product_id, int) or product_id not in PRODUCTS:
        return jsonify(error="unknown product"), 404
    if not isinstance(quantity, int) or quantity < 1:
        return jsonify(error="quantity must be a positive integer"), 400

    with SessionLocal() as session:
        row = session.get(CartItem, (user_id, product_id))
        if row:
            row.quantity += quantity
        else:
            session.add(CartItem(user_id=user_id, product_id=product_id, quantity=quantity))
        session.commit()
        return jsonify(build_cart(session, user_id)), 201


@app.delete("/cart/<user_id>/items/<int:product_id>")
def remove_item(user_id, product_id):
    with SessionLocal() as session:
        row = session.get(CartItem, (user_id, product_id))
        if not row:
            return jsonify(error="item not in cart"), 404
        if request.args.get("one") and row.quantity > 1:
            row.quantity -= 1
        else:
            session.delete(row)
        session.commit()
        return jsonify(build_cart(session, user_id))