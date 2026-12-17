# Cagolfcartwholesale Backend

Easy-to-use inventory management platform for your wholesale golf cart website.

## Features
- **Public website** that automatically shows current inventory
- **Admin panel** (`/admin`) to add, view, and delete inventory
- Upload product photos directly
- All data stored in `inventory.json` (easy to back up)
- Photos stored in `static/uploads/`

## How to Run

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Start the server:
   ```bash
   python app.py
   ```

3. Open in your browser:
   - Public site: http://localhost:5000
   - Admin panel: http://localhost:5000/admin

## Adding Inventory
1. Go to `/admin`
2. Fill out the form (Model Name is required)
3. Upload a photo
4. Click "Add to Inventory"
5. The public site updates immediately

## Deployment
This is a simple Flask app. You can deploy it to:
- Railway
- Render
- PythonAnywhere
- Any VPS with Python

Just set the start command to `python app.py` (or use gunicorn for production).

## Notes
- Sample data is loaded automatically on first run
- To reset inventory, delete `inventory.json`
- Update contact email/phone in the templates as needed
