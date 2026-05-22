# test_import.py
from backend.app import app

if app:
    print("✅ Import works! Flask app is ready.")
else:
    print("❌ Something is wrong, app is None")