from flask import Flask, render_template, request, jsonify, send_from_directory
import json
import os
from datetime import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

INVENTORY_FILE = 'inventory.json'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'gif'}

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def load_inventory():
    if os.path.exists(INVENTORY_FILE):
        with open(INVENTORY_FILE, 'r') as f:
            return json.load(f)
    return []

def save_inventory(data):
    with open(INVENTORY_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- Public API ---
@app.route('/api/inventory')
def get_inventory():
    items = load_inventory()
    # Only return available/reserved for public
    public = [i for i in items if i.get('status', 'Available') in ('Available', 'Reserved')]
    return jsonify(public)

@app.route('/api/inventory/<item_id>')
def get_item(item_id):
    items = load_inventory()
    item = next((i for i in items if i['id'] == item_id), None)
    if item:
        return jsonify(item)
    return jsonify({'error': 'Not found'}), 404

# --- Admin API ---
@app.route('/api/admin/inventory', methods=['GET'])
def admin_get_all():
    return jsonify(load_inventory())

@app.route('/api/admin/inventory', methods=['POST'])
def admin_add():
    items = load_inventory()
    data = request.form.to_dict()
    
    # Handle image upload
    image_url = ''
    if 'photo' in request.files:
        file = request.files['photo']
        if file and allowed_file(file.filename):
            filename = secure_filename(f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}")
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            image_url = f"/static/uploads/{filename}"
    
    new_item = {
        'id': str(int(datetime.now().timestamp() * 1000)),
        'model_name': data.get('model_name', ''),
        'brand': data.get('brand', ''),
        'year': data.get('year', ''),
        'type': data.get('type', ''),
        'seating': data.get('seating', ''),
        'power_source': data.get('power_source', ''),
        'voltage_engine': data.get('voltage_engine', ''),
        'color': data.get('color', ''),
        'condition': data.get('condition', ''),
        'price': data.get('price', ''),
        'quantity': data.get('quantity', '1'),
        'key_features': data.get('key_features', ''),
        'description': data.get('description', ''),
        'status': data.get('status', 'Available'),
        'image_url': image_url or data.get('image_url', ''),
        'created_at': datetime.now().isoformat()
    }
    items.append(new_item)
    save_inventory(items)
    return jsonify(new_item), 201

@app.route('/api/admin/inventory/<item_id>', methods=['DELETE'])
def admin_delete(item_id):
    items = load_inventory()
    items = [i for i in items if i['id'] != item_id]
    save_inventory(items)
    return jsonify({'success': True})

@app.route('/api/admin/inventory/<item_id>', methods=['PUT'])
def admin_update(item_id):
    items = load_inventory()
    data = request.form.to_dict()
    for item in items:
        if item['id'] == item_id:
            for key in ['model_name', 'brand', 'year', 'type', 'seating', 'power_source', 
                        'voltage_engine', 'color', 'condition', 'price', 'quantity', 
                        'key_features', 'description', 'status']:
                if key in data:
                    item[key] = data[key]
            # Handle new photo
            if 'photo' in request.files:
                file = request.files['photo']
                if file and allowed_file(file.filename):
                    filename = secure_filename(f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}")
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(filepath)
                    item['image_url'] = f"/static/uploads/{filename}"
            save_inventory(items)
            return jsonify(item)
    return jsonify({'error': 'Not found'}), 404

# --- Pages ---
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/inventory')
def inventory_page():
    return render_template('inventory.html')

@app.route('/admin')
def admin():
    return render_template('admin.html')

@app.route('/product/<item_id>')
def product(item_id):
    return render_template('product.html', item_id=item_id)

if __name__ == '__main__':
    # Seed with sample data if empty
    if not load_inventory():
        samples = [
            {
                'id': '1',
                'model_name': 'Onward 4-Passenger',
                'brand': 'Club Car',
                'year': '2023',
                'type': 'Street Legal',
                'seating': '4',
                'power_source': 'Electric',
                'voltage_engine': '48V Lithium',
                'color': 'White',
                'condition': 'New',
                'price': 'Call for Quote',
                'quantity': '5',
                'key_features': 'LED lights, digital dash, lifted suspension',
                'description': 'Premium street-legal 4-passenger electric golf cart with lithium battery and modern amenities.',
                'status': 'Available',
                'image_url': '/static/images/onward.jpg'
            },
            {
                'id': '2',
                'model_name': 'Precedent 6-Passenger',
                'brand': 'Club Car',
                'year': '2022',
                'type': 'Lifted',
                'seating': '6',
                'power_source': 'Gas',
                'voltage_engine': 'Subaru 429cc',
                'color': 'Black',
                'condition': 'Refurbished',
                'price': '$8,500',
                'quantity': '2',
                'key_features': 'Lift kit, alloy wheels, stereo',
                'description': 'Refurbished 6-passenger gas golf cart with lift kit. Great for rough terrain and group transport.',
                'status': 'Available',
                'image_url': '/static/images/precedent.jpg'
            },
            {
                'id': '3',
                'model_name': 'RXV Elite',
                'brand': 'E-Z-GO',
                'year': '2024',
                'type': 'Street Legal',
                'seating': '2',
                'power_source': 'Electric',
                'voltage_engine': '48V',
                'color': 'Blue',
                'condition': 'New',
                'price': 'Call for Quote',
                'quantity': '3',
                'key_features': 'Independent front suspension, regenerative braking',
                'description': 'Sleek 2-passenger electric cart with advanced suspension for a smooth ride.',
                'status': 'Reserved',
                'image_url': '/static/images/rxv.jpg'
            }
        ]
        save_inventory(samples)
    app.run(host='0.0.0.0', port=5000, debug=True)
