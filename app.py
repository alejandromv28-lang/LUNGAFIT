from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3

app = Flask(templetes_folder='templates')
app.secret_key = 'lungafit_secret'

from flask import Flask, render_template

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register')
def register():
    return "<h1>Página de registro</h1>"

@app.route('/store')
def store():
    return "<h1>Tienda como invitado</h1>"

if __name__ == '__main__':
    app.run(debug=True)

import sqlite3La ejecución en ventana interactiva requere la extensión de Jupyter. ¿Desea instalarla? Más información.
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, session, flash, g, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database.db"

app = Flask(template_folder='templates')
app.secret_key = "cambiame_por_una_clave_segura"  # reemplaza en producción

# -----------------------
# Utilidades para DB
# -----------------------
def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(str(DB_PATH))
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db:
        db.close()

def init_db():
    db = get_db()
    cur = db.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        email TEXT UNIQUE,
        password_hash TEXT
    )""")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        items TEXT,
        total REAL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )""")
    db.commit()

# -----------------------
# Productos (semilla)
# -----------------------
PRODUCTS = [
    {"id": 1, "name": "Whey Protein 2kg", "price": 59.99, "img": "https://picsum.photos/seed/whey/400/300"},
    {"id": 2, "name": "Pre-Workout Booster", "price": 29.50, "img": "https://picsum.photos/seed/prework/400/300"},
    {"id": 3, "name": "Creatine 300g", "price": 19.99, "img": "https://picsum.photos/seed/creatine/400/300"},
    {"id": 4, "name": "Vitamin Pack", "price": 14.90, "img": "https://picsum.photos/seed/vitamin/400/300"},
]

# -----------------------
# Rutas
# -----------------------
@app.before_first_request
def setup():
    init_db()

@app.route("/")
def index():
    # Interfaz inicial azul con texto centrado y botones para registro o tienda como invitado
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()
        if not username or not email or not password:
            flash("Completa todos los campos", "danger")
            return redirect(url_for("register"))
        db = get_db()
        cur = db.cursor()
        pw_hash = generate_password_hash(password)
        try:
            cur.execute("INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                        (username, email, pw_hash))
            db.commit()
            flash("Registro exitoso. Ya puedes entrar a la tienda.", "success")
            return redirect(url_for("store"))
        except sqlite3.IntegrityError:
            flash("Usuario o correo ya registrado.", "danger")
            return redirect(url_for("register"))
    return render_template("register.html")

@app.route("/store")
def store():
    # Ver productos
    return render_template("store.html", products=PRODUCTS)

@app.route("/add_to_cart", methods=["POST"])
def add_to_cart():
    prod_id = int(request.form.get("product_id"))
    qty = int(request.form.get("quantity", 1))
    # buscar producto
    product = next((p for p in PRODUCTS if p["id"] == prod_id), None)
    if product is None:
        return jsonify({"ok": False, "msg": "Producto no encontrado"}), 404
    cart = session.get("cart", {})
    item = cart.get(str(prod_id), {"id": product["id"], "name": product["name"], "price": product["price"], "qty": 0, "img": product["img"]})
    item["qty"] += qty
    cart[str(prod_id)] = item
    session["cart"] = cart
    session.modified = True
    return jsonify({"ok": True, "cart_count": sum(i["qty"] for i in cart.values())})

@app.route("/cart")
def cart():
    cart = session.get("cart", {})
    items = list(cart.values())
    total = sum(it["price"] * it["qty"] for it in items)
    return render_template("cart.html", items=items, total=total)

@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    cart = session.get("cart", {})
    if not cart:
        flash("El carrito está vacío.", "warning")
        return redirect(url_for("store"))
    items = list(cart.values())
    total = sum(it["price"] * it["qty"] for it in items)
    if request.method == "POST":
        # Simular pago virtual
        user_email = request.form.get("email", "invitado@lungafit")
        db = get_db()
        cur = db.cursor()
        import json
        cur.execute("INSERT INTO orders (user_id, items, total) VALUES (?, ?, ?)",
                    (None, json.dumps(items), total))
        db.commit()
        session.pop("cart", None)
        flash("Pago simulado realizado. ¡Gracias por tu compra!", "success")
        return render_template("checkout.html", success=True, total=total)
    return render_template("checkout.html", success=False, total=total)

@app.route("/clear_cart", methods=["POST"])
def clear_cart():
    session.pop("cart", None)
    return redirect(url_for("store"))

# Ruta para mostrar cantidad de items en el carrito (AJAX)
@app.route("/cart_count")
def cart_count():
    cart = session.get("cart", {})
    return jsonify({"count": sum(i["qty"] for i in cart.values())})

if __name__ == "__main__":
    app.run(debug=True)

    from flask import Flask, render_template

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register')
def register():
    return "Página de registro"

if __name__ == '__main__':
    app.run(debug=True)
    
    from flask import Flask, render_template

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/store')
def store():
    return render_template('store.html')

if __name__ == '__main__':
    app.run(debug=True)



@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        conn = get_db()
        conn.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                     (username, email, password))
        conn.commit()
        conn.close()

        flash('Registro exitoso')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE email=? AND password=?",
                            (email, password)).fetchone()
        conn.close()

        if user:
            session['user'] = user['username']
            return redirect(url_for('store'))
        else:
            flash('Credenciales incorrectas')

    return render_template('login.html')


@app.route('/store')
def store():
    return render_template('store.html')


@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('index'))


if __name__ == '__main__':
    init_db()
    app.run(debug=True)
