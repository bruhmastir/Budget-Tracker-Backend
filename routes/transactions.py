from flask import request, jsonify
from models import db, Category, User, Item, PaymentMethod, Transaction
from . import bp

#user_id, payment_method_id, transaction_type, amount, destination_payment_method_id, category_id, item_id, quantity, unit, description, date

@bp.route('/create-transaction', methods=['POST'])
def create_transaction():
    message = ''
    inputs = list(request.form.keys())
    # Check if all required fields are present
    required_fields = ['user_id', 'payment_method_id', 'transaction_type', 'amount', 'date']
    for field in required_fields:
        if field not in inputs:
            return jsonify({'error': f'Missing required field: {field}'}), 400
    # Check if transaction_type is valid
    transaction_type = request.form.get('transaction_type')
    if transaction_type not in ['income', 'expense', 'transfer']:
        return jsonify({'error': 'Invalid transaction type'}), 400
    # Check if user_id is valid
    user_id = request.form.get('user_id')
    if User.query.get(user_id) is None:
        return jsonify({'error': 'User not found'}), 404
    # Check if payment_method_id is valid
    payment_method_id = request.form.get('payment_method_id')
    if PaymentMethod.query.get(payment_method_id) is None:
        return jsonify({'error': 'Payment method not found'}), 404
    
    amount = request.form.get('amount')
    date = request.form.get('date')
    description = request.form.get('description') if request.form.get('description') else None

    if transaction_type == 'expense':
        category_id = request.form.get('category_id')
        item_id = request.form.get('item_id')
        category = Category.query.get(category_id)
        if category_id and category is None:
            return jsonify({'error': 'Category not found'}), 404
        if item_id and Item.query.get(item_id) is None:
            return jsonify({'error': 'Item not found'}), 404
        if category and category.track_inventory:
            quantity = request.form.get('quantity')
            unit = request.form.get('unit')
            if not quantity or not unit:
                return jsonify({'error': 'Missing required fields for inventory tracking'}), 400
            transaction = Transaction(
                user_id=user_id,
                payment_method_id=payment_method_id,
                transaction_type=transaction_type,
                amount=amount,
                category_id=category_id,
                item_id=item_id,
                quantity=quantity,
                unit=unit,
                description=description,
                date=date
            )
            db.session.add(transaction)
            message += 'Transaction created with inventory tracking'
            Item.query.filter_by(id=item_id).update({'quantity': Item.query.get(item_id).quantity + quantity})
            message += f'\nItem {item_id} quantity updated to {Item.query.get(item_id).quantity}'
            PaymentMethod.query.filter_by(id=payment_method_id).update({'balance': PaymentMethod.query.get(payment_method_id).balance - amount})
            message += f'\nPayment method {payment_method_id} balance updated to {PaymentMethod.query.get(payment_method_id).balance}'
        elif category and not category.track_inventory:
            transaction = Transaction(
                user_id=user_id,
                payment_method_id=payment_method_id,
                transaction_type=transaction_type,
                amount=amount,
                category_id=category_id,
                item_id=item_id,
                description=description,
                date=date
            )
            db.session.add(transaction)
            message += 'Transaction created without inventory tracking'
            PaymentMethod.query.filter_by(id=payment_method_id).update({'balance': PaymentMethod.query.get(payment_method_id).balance - amount})
            message += f'\nPayment method {payment_method_id} balance updated to {PaymentMethod.query.get(payment_method_id).balance}'
    elif transaction_type == 'transfer':
        destination_payment_method_id = request.form.get('destination_payment_method_id')
        if destination_payment_method_id and PaymentMethod.query.get(destination_payment_method_id) is None:
            return jsonify({'error': 'Destination payment method not found'}), 404
        transaction = Transaction(
            user_id=user_id,
            payment_method_id=payment_method_id,
            transaction_type=transaction_type,
            amount=amount,
            destination_payment_method_id=destination_payment_method_id,
            description=description,
            date=date
        )
        db.session.add(transaction)
        message += 'Transaction created with transfer'
        PaymentMethod.query.filter_by(id=payment_method_id).update({'balance': PaymentMethod.query.get(payment_method_id).balance - amount})
        message += f'\nPayment method {payment_method_id} balance updated to {PaymentMethod.query.get(payment_method_id).balance}'
        PaymentMethod.query.filter_by(id=destination_payment_method_id).update({'balance': PaymentMethod.query.get(destination_payment_method_id).balance + amount})
        message += f'\nDestination payment method {destination_payment_method_id} balance updated to {PaymentMethod.query.get(destination_payment_method_id).balance}'
    elif transaction_type == 'income':
        transaction = Transaction(
            user_id=user_id,
            payment_method_id=payment_method_id,
            transaction_type=transaction_type,
            amount=amount,
            description=description,
            date=date
        )
        db.session.add(transaction)
        message += 'Transaction created with income'
        PaymentMethod.query.filter_by(id=payment_method_id).update({'balance': PaymentMethod.query.get(payment_method_id).balance + amount})
        message += f'\nPayment method {payment_method_id} balance updated to {PaymentMethod.query.get(payment_method_id).balance}'
    else:
        return jsonify({'error': 'Invalid transaction type'}), 400
    
    # db.session.add(transaction)
    db.session.commit()
    return jsonify({'message': message, 'id': transaction.id, 'user_id': transaction.user_id}), 201

@bp.route('/get-transactions/<int:user_id>', methods=['GET'])
def get_transactions(user_id):
    if not user_id and not User.query.get(user_id):
        return jsonify({'error': 'User not found'}), 404
    transactions = Transaction.query.filter_by(user_id=user_id).all()
    if not transactions:
        return jsonify({'error': 'No transactions found for this user'}), 404
    transaction_list = []
    for transaction in transactions:
        transaction_data = {}
        for column in transaction.__table__.columns:
            transaction_data[column.name] = getattr(transaction, column.name)
        transaction_list.append(transaction_data)
    return jsonify(transaction_list), 200

@bp.route('/get-transaction/<int:transaction_id>', methods=['GET'])
def get_transaction(transaction_id):
    transaction = Transaction.query.get(transaction_id)
    if not transaction:
        return jsonify({'error': 'Transaction not found'}), 404
    transaction_data = {}
    for column in transaction.__table__.columns:
        transaction_data[column.name] = getattr(transaction, column.name)
    return jsonify(transaction_data), 200
    # return jsonify({'id': transaction.id, 'name': transaction.name, 'track_inventory': transaction.track_inventory}), 200

@bp.route('/delete-transaction/<int:transaction_id>', methods=['DELETE'])
def delete_transaction(transaction_id):
    transaction = Transaction.query.get(transaction_id)
    if not transaction:
        return jsonify({'error': 'Transaction not found'}), 404

    db.session.delete(transaction)
    db.session.commit()
    return jsonify({'message': 'Transaction deleted'}), 200
