from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
import os
import logging
from logging.handlers import TimedRotatingFileHandler  # Import the handler
from models import db, User, Category, PaymentMethod, Item
import datetime
from routes import bp as api_blueprint

basedir = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# db = SQLAlchemy(app)

db.init_app(app)

#####################################################################################################################################################################################################################
#####################################################################################################################################################################################################################
#####################################################################################################################################################################################################################
#####################################################################################################################################################################################################################
# Configure logging
log_dir = os.path.join(basedir, 'logs')  # Create a logs directory
if not os.path.exists(log_dir):
    os.makedirs(log_dir)

log_file_path = os.path.join(log_dir, 'app.log')
handler = TimedRotatingFileHandler(
    log_file_path,
    when="D",        # Rotate daily
    interval=1,     # Rotate every day
    backupCount=10,  # Keep the last 10 days' logs
    encoding='utf-8'
)
handler.suffix = "%Y-%m-%d"  # Append date to the log file name

# Create a custom formatter
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)

# Get the application logger and add the handler
logger = logging.getLogger(__name__)
logger.addHandler(handler)
logger.setLevel(logging.INFO)  # Set the logging level

def delete_old_logs(log_dir, keep_days=10):
    """Deletes log files older than the specified number of days."""
    now = datetime.datetime.now()
    for filename in os.listdir(log_dir):
        filepath = os.path.join(log_dir, filename)
        if os.path.isfile(filepath) and filename != 'app.log':  # Don't delete app.log
            try:
                file_creation_time = datetime.datetime.fromtimestamp(os.path.getmtime(filepath))
                if (now - file_creation_time).days > keep_days:
                    os.remove(filepath)
                    logger.info(f"Deleted old log file: {filename}")
            except Exception as e:
                logger.error(f"Error deleting log file {filename}: {e}")
#####################################################################################################################################################################################################################
#####################################################################################################################################################################################################################
#####################################################################################################################################################################################################################
#####################################################################################################################################################################################################################
# Import the routes

# Register the blueprint
app.register_blueprint(api_blueprint)

@app.route('/')
def hello_world():
    logger.info("Root URL ('/') was accessed.")
    return jsonify({'message': 'Welcome to the Budget Tracker API!'})

# Create a new user
@app.route('/users', methods=['POST'])
def create_user():
    user = User()
    db.session.add(user)
    db.session.commit()
    return jsonify({'message': 'User created', 'user_id': user.id}), 201

# Get all users
@app.route('/users', methods=['GET'])
def get_users():
    users = User.query.all()
    return jsonify([{'id': u.id} for u in users]), 200


# Create a payment method
@app.route('/payment_methods', methods=['POST'])
def create_payment_method():
    data = request.get_json()
    user_id = data.get('user_id')
    name = data.get('name')
    balance = data.get('balance', 0.0)

    if not user_id or not name:
        return jsonify({'error': 'Missing user_id or name'}), 400

    payment_method = PaymentMethod(user_id=user_id, name=name, balance=balance)
    db.session.add(payment_method)
    db.session.commit()
    return jsonify({'message': 'Payment method created'}), 201

# Get all payment methods
@app.route('/payment_methods', methods=['GET'])
def get_payment_methods():
    methods = PaymentMethod.query.all()
    return jsonify([
        {'id': m.id, 'user_id': m.user_id, 'name': m.name, 'balance': m.balance}
        for m in methods
    ]), 200


# Create a category
@app.route('/categories', methods=['POST'])
def create_category():
    data = request.get_json()
    user_id = data.get('user_id')
    name = data.get('name')
    track_inventory = data.get('track_inventory', False)

    if not user_id or not name:
        return jsonify({'error': 'Missing user_id or name'}), 400

    category = Category(user_id=user_id, name=name, track_inventory=track_inventory)
    db.session.add(category)
    db.session.commit()
    return jsonify({'message': 'Category created'}), 201

# Get all categories
@app.route('/categories', methods=['GET'])
def get_categories():
    categories = Category.query.all()
    return jsonify([
        {'id': c.id, 'user_id': c.user_id, 'name': c.name, 'track_inventory': c.track_inventory}
        for c in categories
    ]), 200


# Create an item (for inventory)
@app.route('/items', methods=['POST'])
def create_item():
    data = request.get_json()
    category_id = data.get('category_id')
    name = data.get('name')
    quantity = data.get('quantity', 0.0)
    unit = data.get('unit')  # optional

    if not category_id or not name:
        return jsonify({'error': 'Missing category_id or name'}), 400

    item = Item(category_id=category_id, name=name, quantity=quantity, unit=unit)
    db.session.add(item)
    db.session.commit()
    return jsonify({'message': 'Item added'}), 201

# Get all items
@app.route('/items', methods=['GET'])
def get_items():
    items = Item.query.all()
    return jsonify([
        {'id': i.id, 'category_id': i.category_id, 'name': i.name, 'quantity': i.quantity, 'unit': i.unit}
        for i in items
    ]), 200


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        logger.info("Database tables created (if not already present).")
    logger.info("Flask application starting...")
    # Delete old logs on startup
    delete_old_logs(log_dir)
    app.run(debug=True)