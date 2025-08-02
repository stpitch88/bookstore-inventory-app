from flask import Flask, render_template_string, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)
app.secret_key = 'super_secret_key_123'
DB_PATH = 'bookstore_project.db'

# === NEW TEMPLATE FOR CHECKOUT PAGE ===
CHECKOUT_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Checkout</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
</head>
<body class="bg-light">
<div class="container py-4">
    <h1 class="mb-4">Checkout</h1>
    <ul class="list-group mb-4">
        {% for item in session.get('cart', []) %}
            <li class="list-group-item d-flex justify-content-between">
                <span>{{ item.title }}</span>
                <span>${{ item.price }}</span>
            </li>
        {% endfor %}
        <li class="list-group-item d-flex justify-content-between active">
            <strong>Total</strong>
            <strong>${{ total_price | round(2) }}</strong>
        </li>
    </ul>
    <form method="post" action="/confirm_purchase">
        <button class="btn btn-success btn-lg" type="submit">Confirm Purchase</button>
    </form>
    <a href="/" class="btn btn-secondary mt-3">Continue Shopping</a>
</div>
</body>
</html>
"""

# === UPDATED TEMPLATE FOR HOME PAGE ===
HOME_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Bookstore</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
</head>
<body class="bg-light">
<div class="container py-4">
    <h1 class="mb-4">📚 Bookstore Inventory</h1>
    <form method='get' class="input-group mb-4">
        <input type='text' class="form-control" name='q' placeholder='Search by title or author'>
        <button class="btn btn-primary" type='submit'>Search</button>
    </form>

    {% if session.get('cart_message') %}
    <div class="alert alert-success alert-dismissible fade show" role="alert">
        {{ session.pop('cart_message', None) }}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    </div>
    {% endif %}

    <table class="table table-bordered table-striped">
        <thead class="table-dark">
            <tr>
                <th>Title</th><th>Author</th><th>Genre</th><th>Condition</th><th>Stock</th><th>Price</th><th>Add</th>
            </tr>
        </thead>
        <tbody>
        {% for book in books %}
        <tr>
            <td>{{ book[0] }}</td>
            <td>{{ book[1] }}</td>
            <td>{{ book[2] }}</td>
            <td>{{ book[3] }}</td>
            <td>{{ book[4] }}</td>
            <td>${{ book[5] }}</td>
            <td>
                <form method="post" action="/add_to_cart">
                    <input type="hidden" name="title" value="{{ book[0] }}">
                    <input type="hidden" name="price" value="{{ book[5] }}">
                    <button class="btn btn-sm btn-success" type="submit">Add to Cart</button>
                </form>
            </td>
        </tr>
        {% endfor %}
        </tbody>
    </table>

    <h2 class="mt-5">🛒 Cart</h2>
    <ul class="list-group">
        {% for item in session.get('cart', []) %}
            <li class="list-group-item d-flex justify-content-between">
                <span>{{ item.title }}</span>
                <span>${{ item.price }}</span>
            </li>
        {% else %}
            <li class="list-group-item">Cart is empty.</li>
        {% endfor %}
    </ul>
    
    {# NEW: Add Checkout button only if cart is not empty #}
    {% if session.get('cart') %}
        <a href="/checkout" class="btn btn-primary mt-3">Checkout</a>
    {% endif %}
    
</div>
</body>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</html>
"""


def query_books(search_query=None):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    if search_query:
        search_term = f'%{search_query.lower()}%'
        cursor.execute('''
            SELECT b.Title, b.Author, g.GenreName, c.ConditionLabel, b.QuantityInStock, b.SellingPrice
            FROM Books b
            JOIN Genres g ON b.GenreID = g.GenreID
            JOIN Conditions c ON b.ConditionID = c.ConditionID
            WHERE LOWER(b.Title) LIKE ? OR LOWER(b.Author) LIKE ?
        ''', (search_term, search_term))
    else:
        cursor.execute('''
            SELECT b.Title, b.Author, g.GenreName, c.ConditionLabel, b.QuantityInStock, b.SellingPrice
            FROM Books b
            JOIN Genres g ON b.GenreID = g.GenreID
            JOIN Conditions c ON b.ConditionID = c.ConditionID
            WHERE b.QuantityInStock > 0
        ''')
    results = cursor.fetchall()
    conn.close()
    return results

@app.route('/')
def home():
    search = request.args.get('q', '')
    books = query_books(search)
    return render_template_string(HOME_TEMPLATE, books=books)

@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    title = request.form['title']
    price = float(request.form['price'])

    if 'cart' not in session:
        session['cart'] = []

    session['cart'].append({'title': title, 'price': price})
    session.modified = True
    return redirect(url_for('home'))

# === NEW: Checkout route ===
@app.route('/checkout')
def checkout():
    cart = session.get('cart', [])
    total_price = sum(item['price'] for item in cart)
    return render_template_string(CHECKOUT_TEMPLATE, total_price=total_price)

# === NEW: Confirm Purchase route ===
@app.route('/confirm_purchase', methods=['POST'])
def confirm_purchase():
    # Clear the cart after a successful "purchase"
    session.pop('cart', None)
    
    # Add a success message to display on the home page
    session['cart_message'] = "Your order has been placed successfully!"
    
    # Redirect back to the home page
    return redirect(url_for('home'))


if __name__ == '__main__':
    print("🚀 Launching Bookstore App on port 5000...")
    app.run(debug=True, port=5000)