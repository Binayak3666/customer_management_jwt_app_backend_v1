from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from models.customer import Customer
from bson import ObjectId
import os
import csv
from werkzeug.utils import secure_filename
from datetime import datetime

customer_bp = Blueprint('customer', __name__)
UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'csv'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@customer_bp.route('/create_customers', methods=['POST'])
@jwt_required()
def create_customer():
    current_user = get_jwt_identity()  # This will now be a string (username)
    claims = get_jwt()
    user_role = claims.get("role")
    print("Current user:", current_user)
    print("User role:", user_role)
    print("Method:", request.method)
    print("URL:", request.url)
    if user_role != 'admin':
        return jsonify({'message': 'Admin access required'}), 403

    data = request.form.to_dict()
    file = request.files.get('image')
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, 'images', filename)
        file.save(file_path)
        data['image'] = file_path

    data['created_at'] = datetime.utcnow()
    result = Customer.create_customer(data)
    return jsonify({'message': 'Customer created', 'id': str(result.inserted_id)}), 201

@customer_bp.route('/customers', methods=['GET'])
@jwt_required(optional=True)
def get_customers():
    current_user = get_jwt_identity()  # This will now be a string (username)
    claims = get_jwt()
    user_role = claims.get("role")
    print('Current user:', current_user)
    print('User role:', user_role)
    print("Method:", request.method)
    print("URL:", request.url)
    print("Headers:", dict(request.headers))
    print("Query Params:", request.args.to_dict())
    print("Body Data:", request.get_data(as_text=True))

    customers = Customer.get_all_customers()
    for customer in customers:
        customer['_id'] = str(customer['_id'])
    return jsonify(customers), 200

@customer_bp.route('/customers/<id>', methods=['GET'])
@jwt_required()
def get_customer(id):
    customer = Customer.get_customer_by_id(ObjectId(id))
    if customer:
        customer['_id'] = str(customer['_id'])
        return jsonify(customer), 200
    return jsonify({'message': 'Customer not found'}), 404

@customer_bp.route('/customers/<id>', methods=['PUT'])
@jwt_required()
def update_customer(id):
    current_user = get_jwt_identity()  # This will now be a string (username)
    claims = get_jwt()
    user_role = claims.get("role")
    if user_role != 'admin':
        return jsonify({'message': 'Admin access required'}), 403

    data = request.form.to_dict()
    file = request.files.get('image')
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, 'images', filename)
        file.save(file_path)
        data['image'] = file_path

    result = Customer.update_customer(ObjectId(id), data)
    if result.modified_count:
        return jsonify({'message': 'Customer updated'}), 200
    return jsonify({'message': 'Customer not found'}), 404

@customer_bp.route('/customers/<id>', methods=['DELETE'])
@jwt_required()
def delete_customer(id):
    current_user = get_jwt_identity()
    if current_user['role'] != 'admin':
        return jsonify({'message': 'Admin access required'}), 403

    result = Customer.delete_customer(ObjectId(id))
    if result.deleted_count:
        return jsonify({'message': 'Customer deleted'}), 200
    return jsonify({'message': 'Customer not found'}), 404

@customer_bp.route('/customers/upload-csv', methods=['POST'])
@jwt_required()
def upload_csv():
    current_user = get_jwt_identity()
    if current_user['role'] != 'admin':
        return jsonify({'message': 'Admin access required'}), 403

    file = request.files.get('file')
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, 'csv', filename)
        file.save(file_path)

        with open(file_path, newline='') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                row['created_at'] = datetime.utcnow()
                Customer.create_customer(row)
        return jsonify({'message': 'CSV uploaded and processed'}), 200
    return jsonify({'message': 'Invalid file'}), 400

@customer_bp.route('/customers/download-csv', methods=['GET'])
@jwt_required()
def download_csv():
    customers = Customer.get_all_customers()
    output = os.path.join(UPLOAD_FOLDER, 'csv', 'customers_export.csv')
    with open(output, 'w', newline='') as csvfile:
        fields = ['name', 'email', 'phone', 'image', 'created_at']
        writer = csv.DictWriter(csvfile, fieldnames=fields)
        writer.writeheader()
        for customer in customers:
            customer.pop('_id')
            writer.writerow(customer)
    return send_file(output, as_attachment=True)