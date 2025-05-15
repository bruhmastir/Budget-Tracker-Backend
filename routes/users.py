from flask import request, jsonify
from models import db, User
from . import bp

@bp.route('/create-user', methods=['POST'])
def create_user():
    user = User()
    user.name = request.form.get('name')
    db.session.add(user)
    db.session.commit()
    return jsonify({'message': 'User created', 'user_id': user.id, 'user_name': user.name}), 201

@bp.route('/get-users', methods=['GET'])
def get_users():
    users = User.query.all()
    return jsonify([{'id': u.id, 'name': u.name} for u in users]), 200

@bp.route('/get-user/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = User.query.get(user_id)
    if user:
        return jsonify({'id': user.id, 'name': user.name}), 200
    else:
        return jsonify({'error': 'User not found'}), 404

@bp.route('/delete-user/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    user = User.query.get(user_id)
    if user:
        db.session.delete(user)
        db.session.commit()
        return jsonify({'message': 'User deleted'}), 200
    else:
        return jsonify({'error': 'User not found'}), 404

