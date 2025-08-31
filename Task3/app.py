import os
from flask import Flask, render_template, request, redirect, session, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'abc123secure'

UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Example everyday product data (images can be local or remote)
PRODUCTS = [
    {
        "id": 1,
        "name": "Fresh Milk (1L)",
        "desc": "Dairy milk from local farms.",
        "price": 52,
        "img": "uploads/milk.jpg"
    },
    {
        "id": 2,
        "name": "Whole Wheat Bread",
        "desc": "Soft and healthy brown bread.",
        "price": 40,
        "img": "uploads/bread.jpg"
    },
    {
        "id": 3,
        "name": "Organic Eggs (12 Pack)",
        "desc": "Farm-fresh organic eggs.",
        "price": 70,
        "img": "uploads/eggs.jpg"
    },
    {
        "id": 4,
        "name": "Apples (1kg)",
        "desc": "Fresh and juicy apples.",
        "price": 120,
        "img": "uploads/apples.jpg"
    },
    {
        "id": 5,
        "name": "Toothpaste",
        "desc": "100g gel toothpaste.",
        "price": 45,
        "img": "uploads/toothpaste.jpg"
    }
]
users = {}

def get_product(pid):
    for product in PRODUCTS:
        if product['id'] == pid:
            return product
    return None

@app.route('/')
def index():
    logged_in = 'username' in session
    return render_template('index.html', logged_in=logged_in, username=session.get('username'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])
        if username in users:
            flash("Username already exists.")
            return redirect('/signup')
        users[username] = {'email': email, 'password': password}
        session['username'] = username
        session['cart'] = []
        return redirect('/products')
    return render_template('signup.html')

@app.route('/signin', methods=['GET', 'POST'])
def signin():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = users.get(username)
        if not user:
            for u, data in users.items():
                if data['email'] == username:
                    user = data
                    username = u
                    break
        if user and check_password_hash(user['password'], password):
            session['username'] = username
            if 'cart' not in session:
                session['cart'] = []
            return redirect('/products')
        else:
            flash("Invalid credentials.")
            return redirect('/signin')
    return render_template('signin.html')

@app.route('/signout')
def signout():
    session.pop('username', None)
    session.pop('cart', None)
    return redirect('/')

@app.route('/products')
def products():
    if 'username' not in session:
        return redirect('/signin')
    return render_template('products.html', products=PRODUCTS, username=session['username'])

@app.route('/add_to_cart/<int:pid>', methods=['POST'])
def add_to_cart(pid):
    if 'username' not in session:
        return redirect('/signin')
    if 'cart' not in session:
        session['cart'] = []
    cart = session['cart']
    cart.append(pid)
    session['cart'] = cart
    flash('Added to cart!')
    return redirect('/products')

@app.route('/cart')
def cart():
    if 'username' not in session:
        return redirect('/signin')
    cart_pids = session.get('cart', [])
    items = []
    total = 0
    for pid in cart_pids:
        product = get_product(pid)
        if product:
            items.append(product)
            total += product['price']
    return render_template('cart.html', items=items, total=total, username=session['username'])

@app.route('/remove_from_cart/<int:pid>', methods=['POST'])
def remove_from_cart(pid):
    if 'username' not in session:
        return redirect('/signin')
    cart = session.get('cart', [])
    if pid in cart:
        cart.remove(pid)
    session['cart'] = cart
    return redirect('/cart')

@app.route('/add_product', methods=['GET', 'POST'])
def add_product():
    if 'username' not in session:
        return redirect('/signin')
    if request.method == 'POST':
        name = request.form['name']
        desc = request.form['desc']
        price = int(request.form['price'])
        file = request.files['image']

        # Save image
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            img_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(img_path)
            img_url = f'uploads/{filename}'
        else:
            img_url = 'uploads/default.png'

        new_id = max([p['id'] for p in PRODUCTS] or [0]) + 1
        PRODUCTS.append({
            'id': new_id,
            'name': name,
            'desc': desc,
            'price': price,
            'img': img_url,
        })
        flash('Product added!')
        return redirect('/products')

    return render_template('add_product.html', username=session.get('username'))

if __name__ == '__main__':
    app.run(debug=True)
