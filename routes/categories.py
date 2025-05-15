from flask import request, jsonify
from models import db, Category, User
from . import bp

@bp.route('/create-category', methods=['POST'])
def create_category():
    name = request.form.get('name')
    user_id = request.form.get('user_id')

    # Perform validation
    if not name or not user_id:
        return jsonify({'error': 'Missing name or user_id'}), 400
    if User.query.get(user_id) is None:
        return jsonify({'error': 'User not found'}), 404
    if Category.query.filter_by(name=name, user_id=user_id).first():
        return jsonify({'error': 'Category already exists'}), 400
    
    if request.form.get('track_inventory'):
        track_inventory = request.form.get('track_inventory').lower() == 'true'
    
    
    category = Category(name=name, user_id=user_id, track_inventory=track_inventory if track_inventory else False)
    db.session.add(category)
    db.session.commit()
    return jsonify({'message': 'Category created', 'id': category.id, 'user_id': category.user_id, 'track_inventory': category.track_inventory}), 201

@bp.route('/get-categories/<int:user_id>', methods=['GET'])
def get_categories(user_id):
    categories = Category.query.filter_by(user_id=user_id).all()
    return jsonify([{'id': c.id, 'name': c.name, 'track_inventory': c.track_inventory} for c in categories]), 200

@bp.route('/delete-category/<int:category_id>', methods=['DELETE'])
def delete_category(category_id):
    category = Category.query.get(category_id)
    if not category:
        return jsonify({'error': 'Category not found'}), 404

    db.session.delete(category)
    db.session.commit()
    return jsonify({'message': 'Category deleted'}), 200
