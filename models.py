from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    payment_methods = db.relationship('PaymentMethod', backref='user', lazy=True)
    categories = db.relationship('Category', backref='user', lazy=True)
    transactions = db.relationship('Transaction', backref='user', lazy=True)

    def __repr__(self):
        return f'<User {self.id}>'

class PaymentMethod(db.Model):
    __tablename__ = 'payment_methods'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(80), nullable=False)
    balance = db.Column(db.Float, default=0.0)

    def __repr__(self):
        return f'<PaymentMethod {self.name}>'

class Category(db.Model):
    __tablename__ = 'categories'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(80), nullable=False)
    track_inventory = db.Column(db.Boolean, default=False)

    items = db.relationship('Item', backref='category', lazy=True)

    def __repr__(self):
        return f'<Category {self.name}>'

class Item(db.Model):
    __tablename__ = 'items'
    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    name = db.Column(db.String(80), nullable=False)
    quantity = db.Column(db.Float, nullable=True)
    unit = db.Column(db.String(20), nullable=True)



    def __repr__(self):
        return f'<Item {self.name}>'
    
class Transaction(db.Model):
    __tablename__ = 'transactions'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    payment_method_id = db.Column(db.Integer, db.ForeignKey('payment_methods.id'), nullable=False)
    transaction_type = db.Column(db.String(10), nullable=False)  # 'income' or 'expense' or 'transfer'
    amount = db.Column(db.Float, nullable=False)
    destination_payment_method_id = db.Column(db.Integer, db.ForeignKey('payment_methods.id'), nullable=True)  # optional for 'income' and 'expense'
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)  # optional
    item_id = db.Column(db.Integer, db.ForeignKey('items.id'), nullable=True)  # optional
    description = db.Column(db.String(200), nullable=True)
    quantity = db.Column(db.Float, nullable=True)  # optional
    unit = db.Column(db.String(20), nullable=True)  # optional
    date = db.Column(db.DateTime, nullable=False)

    def __repr__(self):
        return f'<Transaction {self.id}>'