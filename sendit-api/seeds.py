"""
Seed script to populate the database with initial data.
Run with: python seeds.py
"""
from database.session import create_db_and_tables, get_session
from models.user import User
from auth import hash_password
from datetime import datetime
import os

def seed_database():
    """Seed the database with initial users and documents."""
    create_db_and_tables()
    
    # Get session properly
    session_gen = get_session()
    session = next(session_gen)
    
    try:
        # Check if users already exist
        existing_users = session.query(User).all()
        if existing_users:
            print("Database already seeded. Skipping...")
            return
        
        # Create admin user
        admin = User(
            username="admin",
            email="admin@sendit.com",
            hashed_password=hash_password("admin123"),
            full_name="System Administrator",
            role="admin",
            is_active=True
        )
        session.add(admin)
        
        # Create manager user
        manager = User(
            username="manager",
            email="manager@sendit.com",
            hashed_password=hash_password("manager123"),
            full_name="Operations Manager",
            role="manager",
            is_active=True
        )
        session.add(manager)
        
        # Create staff users
        staff1 = User(
            username="staff1",
            email="staff1@sendit.com",
            hashed_password=hash_password("staff123"),
            full_name="Staff One",
            role="staff",
            is_active=True
        )
        session.add(staff1)
        
        staff2 = User(
            username="staff2",
            email="staff2@sendit.com",
            hashed_password=hash_password("staff123"),
            full_name="Staff Two",
            role="staff",
            is_active=True
        )
        session.add(staff2)
        
        session.commit()
        
        print("✅ Users created successfully!")
        print(f"  - Admin: admin / admin123")
        print(f"  - Manager: manager / manager123")
        print(f"  - Staff: staff1 / staff123")
        print(f"  - Staff: staff2 / staff123")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        session.rollback()
    finally:
        session.close()

if __name__ == "__main__":
    seed_database()
