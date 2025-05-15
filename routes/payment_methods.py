from flask import request, jsonify
from models import db, PaymentMethod
from . import bp

@bp.route('/create-payment-method', methods=['POST'])
def create_payment_method():
    data = request.get_json()
    payment_method = PaymentMethod(
        user_id=data.get('user_id'),
        name=data.get('name'),
        balance=data.get('balance', 0.0)
    )
    db.session.add(payment_method)
    db.session.commit()
    return jsonify({'message': 'Payment method created'}), 201

@bp.route('/get-payment-methods/<int:user_id>', methods=['GET'])
def get_payment_methods(user_id):
    if not user_id:
        return jsonify({'error': 'User ID is required'}), 400
    if not PaymentMethod.query.get(user_id):
        return jsonify({'error': 'User not found'}), 404
    methods = PaymentMethod.query.filter_by(user_id=user_id).all()
    if not methods:
        return jsonify({'error': 'No payment methods found for this user'}), 404
    return jsonify([
        {'id': m.id, 'user_id': m.user_id, 'name': m.name, 'balance': m.balance}
        for m in methods
    ]), 200

@bp.route('/get-payment-method/<int:payment_method_id>', methods=['GET'])
def get_payment_method(payment_method_id):
    payment_method = PaymentMethod.query.get(payment_method_id)
    if not payment_method:
        return jsonify({'error': 'Payment method not found'}), 404
    return jsonify({
        'id': payment_method.id,
        'user_id': payment_method.user_id,
        'name': payment_method.name,
        'balance': payment_method.balance
    }), 200

@bp.route('/delete-payment-method/<int:payment_method_id>', methods=['DELETE'])
def delete_payment_method(payment_method_id):
    payment_method = PaymentMethod.query.get(payment_method_id)
    if not payment_method:
        return jsonify({'error': 'Payment method not found'}), 404
    db.session.delete(payment_method)
    db.session.commit()
    return jsonify({'message': 'Payment method deleted'}), 200

@bp.route('/update-payment-method/<int:payment_method_id>', methods=['PUT'])
def update_payment_method(payment_method_id):
    data = request.get_json()
    payment_method = PaymentMethod.query.get(payment_method_id)
    if not payment_method:
        return jsonify({'error': 'Payment method not found'}), 404
    payment_method.name = data.get('name', payment_method.name)
    payment_method.balance = data.get('balance', payment_method.balance)
    db.session.commit()
    return jsonify({'message': 'Payment method updated'}), 200