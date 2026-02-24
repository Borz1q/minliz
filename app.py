from flask import Flask, render_template, request, redirect, url_for, session, flash
from database import init_db, db
from models import Product, Order
import os

app = Flask(__name__)
app.secret_key = 'ваш_секретный_ключ_здесь'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///minecraft_licenses.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Инициализация базы данных
with app.app_context():
    init_db()


# Маршруты сайта
@app.route('/')
def index():
    """Главная страница"""
    return render_template('index.html')


@app.route('/products')
def products():
    """Страница с продуктами"""
    all_products = Product.query.all()
    return render_template('products.html', products=all_products)


@app.route('/about')
def about():
    """Страница о нас"""
    return render_template('about.html')


@app.route('/add_to_cart/<int:product_id>')
def add_to_cart(product_id):
    """Добавление товара в корзину"""
    if 'cart' not in session:
        session['cart'] = []

    product = Product.query.get_or_404(product_id)

    # Проверяем, есть ли уже товар в корзине
    cart_item = next((item for item in session['cart'] if item['id'] == product_id), None)

    if cart_item:
        cart_item['quantity'] += 1
    else:
        session['cart'].append({
            'id': product.id,
            'name': product.name,
            'price': product.price,
            'quantity': 1
        })

    session.modified = True
    flash(f'{product.name} добавлен в корзину!', 'success')
    return redirect(url_for('products'))


@app.route('/cart')
def cart():
    """Страница корзины"""
    cart_items = session.get('cart', [])

    # Рассчитываем общую стоимость
    total = sum(item['price'] * item['quantity'] for item in cart_items)

    return render_template('cart.html', cart=cart_items, total=total)


@app.route('/remove_from_cart/<int:index>')
def remove_from_cart(index):
    """Удаление товара из корзины"""
    if 'cart' in session and 0 <= index < len(session['cart']):
        removed_item = session['cart'].pop(index)
        session.modified = True
        flash(f'{removed_item["name"]} удален из корзины!', 'info')

    return redirect(url_for('cart'))


@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    """Оформление заказа"""
    if request.method == 'POST':
        # Получаем данные из формы
        name = request.form.get('name')
        email = request.form.get('email')

        if not name or not email:
            flash('Пожалуйста, заполните все поля!', 'error')
            return redirect(url_for('checkout'))

        # Создаем заказ в базе данных
        new_order = Order(
            customer_name=name,
            customer_email=email,
            total_amount=sum(item['price'] * item['quantity'] for item in session.get('cart', []))
        )

        db.session.add(new_order)
        db.session.commit()

        # Очищаем корзину
        session.pop('cart', None)

        flash('Заказ успешно оформлен! Ссылка на лицензию будет отправлена на ваш email.', 'success')
        return redirect(url_for('index'))

    return render_template('checkout.html')


@app.route('/admin')
def admin():
    """Админ-панель для управления товарами"""
    products = Product.query.all()
    orders = Order.query.all()
    return render_template('admin.html', products=products, orders=orders)


@app.route('/admin/add_product', methods=['POST'])
def add_product():
    """Добавление нового товара (админ)"""
    name = request.form.get('name')
    description = request.form.get('description')
    price = float(request.form.get('price'))
    license_link = request.form.get('license_link')

    new_product = Product(
        name=name,
        description=description,
        price=price,
        license_link=license_link
    )

    db.session.add(new_product)
    db.session.commit()

    flash('Товар успешно добавлен!', 'success')
    return redirect(url_for('admin'))


@app.route('/admin/delete_product/<int:product_id>')
def delete_product(product_id):
    """Удаление товара (админ)"""
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()

    flash('Товар успешно удален!', 'success')
    return redirect(url_for('admin'))


if __name__ == '__main__':
    app.run(debug=True, port=5000)