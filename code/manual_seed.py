from database.session import engine
from models.user import User
from models.patient import Patient
from auth import hash_password
from sqlmodel import Session, SQLModel

print("Creating tables...")
SQLModel.metadata.create_all(engine)
print("Tables created!")

# Check if tables exist by trying to insert a test user
with Session(engine) as session:
    print("Checking if users exist...")
    # Try to create admin
    admin = User(
        username="admin",
        email="admin@clinicguard.com",
        hashed_password=hash_password("admin123"),
        full_name="System Administrator",
        role="admin",
        is_active=True
    )
    session.add(admin)
    session.commit()
    print(f"Admin created with ID: {admin.id}")

print("Done!")