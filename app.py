from flask import Flask, render_template, request, redirect, url_for, flash
from products import Book, Toy, Catalog, Inventory, Cart, Invoice, Order 
app = Flask(__name__)
app.secret_key = "nmghm_store_secret_2026"
book1 = Book("Python Book", 100, "B001")
toy1 = Toy("Teddy Bear", 50, "T001")

catalog = Catalog([book1, toy1])
inventory = Inventory(catalog)
cart = Cart(inventory)
orders = []

inventory.add_stock("B001", 10)
inventory.add_stock("T001", 10)

@app.route("/")
def home():
    search = request.args.get("search", "")
    category = request.args.get("category", "all")

    if search:
        products = [
            product for product in catalog.products
            if search.lower() in product.get_name().lower()
            or search.lower() in product.get_product_id().lower()
        ]
    else:
        products = catalog.products
    if category == "books":
        products = [p for p in products if isinstance(p, Book)]

    elif category == "toys":
        products = [p for p in products if isinstance(p, Toy)]
    return render_template("index.html", products=products)
@app.route("/products")
def products():
    return render_template("products.html", products=catalog.products)
@app.route("/add_to_cart/<product_id>")
def add_to_cart(product_id):
    try:
        cart.add_to_cart(product_id, 1)
        flash("Product added to cart successfully!")
    except ValueError as error:
        flash(str(error))

    return redirect(url_for("home"))
@app.route("/cart")
def view_cart():
    cart_products = []

    for product_id, quantity in cart.items.items():
        product = catalog.search_by_id(product_id)

        cart_products.append({
            "product": product,
            "quantity": quantity,
            "total": product.get_price() * quantity
        })

    return render_template(
        "cart.html",
        cart_products=cart_products,
        subtotal=cart.calculate_subtotal()
    )
@app.route("/remove_from_cart/<product_id>")
def remove_from_cart(product_id):
    try:
        quantity = cart.items[product_id]
        cart.remove_from_cart(product_id, quantity)
        flash("Product removed from cart successfully!")
    except ValueError as error:
        flash(str(error))

    return redirect(url_for("view_cart"))
@app.route("/update_cart/<product_id>", methods=["POST"])
def update_cart(product_id):
    try:
        new_quantity = int(request.form.get("quantity"))
        cart.modify_quantity(product_id, new_quantity)
        flash("Cart updated successfully!")
    except (ValueError, TypeError) as error:
        flash(str(error))

    return redirect(url_for("view_cart"))
@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    if not cart.items:
        flash("Your cart is empty!")
        return redirect(url_for("view_cart"))

    if request.method == "POST":
        country = request.form.get("country", "Other")
        is_student = request.form.get("is_student") == "yes"

        invoice = Invoice(cart, country, is_student)
        result = invoice.calculate_total()
        order = Order(cart, invoice)
        print("ORDER ID:", order.order_id)
        print("ORDER STATUS:", order.status)
        orders.append(order)

        return render_template(
            "invoice.html",
            result=result,
            country=country,
            is_student=is_student,
            order_id=order.order_id,
order_status=order.status
        )

    return render_template("checkout.html")
@app.route("/inventory")
def view_inventory():
    inventory_products = []

    for product in catalog.products:
        inventory_products.append({
            "product": product,
            "stock": inventory.get_stock(product.get_product_id())
        })

    return render_template(
        "inventory.html",
        inventory_products=inventory_products
    )


@app.route("/orders")
def view_orders():
    return render_template(
        "orders.html",
        orders=orders,
        catalog=catalog
    )


@app.route("/update_order/<order_id>", methods=["POST"])
def update_order(order_id):
    for order in orders:
        if order.order_id == order_id:
            new_status = request.form.get("status")

            try:
                order.update_status(new_status)
                flash("Order status updated successfully!")
            except ValueError as error:
                flash(str(error))

            break

    return redirect(url_for("view_orders"))


if __name__ == "__main__":
    app.run(debug=True)