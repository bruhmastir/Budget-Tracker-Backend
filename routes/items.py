from flask import request, jsonify
from models import db, Item, Category
from . import bp

@bp.route('/create-item', methods=['POST'])
def create_item():
    inputs = list(request.form.keys())
    required_fields = ['category_id', 'name']
    for field in required_fields:
        if field not in inputs:
            return jsonify({'error': f'Missing required field: {field}'}), 400
    # Check if category_id is valid
    category_id = request.form.get('category_id')
    if category_id and not Category.query.get(category_id):
        return jsonify({'error': 'Category not found'}), 404
    # Check if item already exists
    existing_item = Item.query.filter_by(name=request.form.get('name'), category_id=category_id).first()
    if existing_item:
        return jsonify({'error': 'Item already exists'}), 400
    # Check if quantity is needed
    if Category.query.get(category_id).track_inventory:
        quantity = request.form.get('quantity')
        unit = request.form.get('unit')
        if not quantity or not unit:
            return jsonify({'error': 'Missing required fields for inventory tracking'}), 400
        item = Item(
            category_id=category_id,
            name=request.form.get('name'),
            quantity=quantity,
            unit=unit
        )
    else:
        # If category does not track inventory
        item = Item(
            category_id=category_id,
            name=request.form.get('name')
        )
    db.session.add(item)
    db.session.commit()

    item_data = {}
    for field in item.__table__.columns:
        item_data[field.name] = getattr(item, field.name)
    return jsonify({'message': 'Item added', 'item': item_data}), 201

@bp.route('/get-user-items/<int:user_id>', methods=['GET'])
def get_items(user_id):
    items = Item.query.filter_by(user_id=user_id).all()
    return jsonify([
        {field.name: getattr(i, field.name) for field in i.__table__.columns}
        for i in items
    ]), 200

@bp.route('/get-item/<int:item_id>', methods=['GET'])
def get_item(item_id):
    item = Item.query.get(item_id)
    if item:
        item_data = {}
        for field in item.__table__.columns:
            item_data[field.name] = getattr(item, field.name)
        return jsonify(item_data), 200
    else:
        return jsonify({'error': 'Item not found'}), 404

@bp.route('/delete-item/<int:item_id>', methods=['DELETE'])
def delete_item(item_id):
    item = Item.query.get(item_id)
    if not item:
        return jsonify({'error': 'Item not found'}), 404
    db.session.delete(item)
    db.session.commit()
    return jsonify({'message': 'Item deleted'}), 200

@bp.route('/update-item/<int:item_id>', methods=['PUT'])
def update_item(item_id):
    item = Item.query.get(item_id)
    if not item:
        return jsonify({'error': 'Item not found'}), 404

    # Update item fields
    for field in request.form.keys():
        if hasattr(item, field):
            setattr(item, field, request.form.get(field))

    db.session.commit()
    item_data = {}
    for field in item.__table__.columns:
        item_data[field.name] = getattr(item, field.name)
    return jsonify({'message': 'Item updated', 'item': item_data}), 200