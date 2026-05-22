from backend.app import create_app
from backend.database import init_db
from backend.database.base import Base, engine

app = create_app()

if __name__ == '__main__':
    init_db()
    print("🚀 UniConnect ready! Login as staff@uniconnect.com / staff123")
    app.run(debug=True)
