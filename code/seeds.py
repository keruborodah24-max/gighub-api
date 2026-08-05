from database.session import create_tables, get_session
from models.user import User
from models.patient import Patient
from auth import hash_password
from datetime import datetime, timedelta
import random
from sqlmodel import select

def seed_database():
    """Seed the database with initial data."""
    create_tables()
    
    with get_session() as session:
        # Check if users already exist - FIXED: use select()
        if session.exec(select(User)).first():
            print("Database already has data. Skipping seed.")
            return
        
        print("Seeding database...")
        
        # Create admin user
        admin = User(
            username="admin",
            email="admin@clinicguard.com",
            hashed_password=hash_password("admin123"),
            full_name="System Administrator",
            role="admin",
            is_active=True
        )
        session.add(admin)
        session.flush()
        
        # Create doctors
        doctors = []
        doctor_names = [
            ("Dr. Sarah", "sarah@clinicguard.com", "sarah123"),
            ("Dr. James", "james@clinicguard.com", "james123"),
            ("Dr. Mary", "mary@clinicguard.com", "mary123"),
            ("Dr. Peter", "peter@clinicguard.com", "peter123"),
            ("Dr. Grace", "grace@clinicguard.com", "grace123")
        ]
        
        for full_name, email, username in doctor_names:
            doctor = User(
                username=username,
                email=email,
                hashed_password=hash_password("doctor123"),
                full_name=full_name,
                role="doctor",
                is_active=True
            )
            session.add(doctor)
            session.flush()
            doctors.append(doctor)
        
        # Create receptionists
        receptionists = [
            User(
                username="reception1",
                email="reception1@clinicguard.com",
                hashed_password=hash_password("reception123"),
                full_name="Alice Johnson",
                role="receptionist",
                is_active=True
            ),
            User(
                username="reception2",
                email="reception2@clinicguard.com",
                hashed_password=hash_password("reception123"),
                full_name="Bob Williams",
                role="receptionist",
                is_active=True
            ),
            User(
                username="reception3",
                email="reception3@clinicguard.com",
                hashed_password=hash_password("reception123"),
                full_name="Carol Davis",
                role="receptionist",
                is_active=True
            )
        ]
        
        for receptionist in receptionists:
            session.add(receptionist)
            session.flush()
        
        # Commit users first
        session.commit()
        
        # Refresh to get IDs
        session.refresh(admin)
        for doctor in doctors:
            session.refresh(doctor)
        for receptionist in receptionists:
            session.refresh(receptionist)
        
        # Create sample patients
        first_names = ["John", "Jane", "Michael", "Sarah", "David", "Emma", "William", "Olivia", "James", "Sophia"]
        last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez"]
        conditions = ["Routine checkup", "Fever", "Headache", "Back pain", "Hypertension", 
                     "Diabetes check", "Pregnancy follow-up", "Asthma", "Allergies", "Skin rash"]
        addresses = ["Moi Ave", "Kenyatta Blvd", "Mama Ngina St", "Uhuru Hwy", "Koinange St"]
        
        patients = []
        for i in range(30):
            # Assign to random doctor (or None for unassigned)
            doctor_choice = random.choice([None] + doctors[:3])
            
            patient = Patient(
                first_name=random.choice(first_names),
                last_name=random.choice(last_names),
                date_of_birth=datetime.now() - timedelta(days=random.randint(365*20, 365*70)),
                phone=f"+2547{random.randint(10000000, 99999999)}",
                email=f"patient{i+1}@example.com" if random.random() > 0.3 else None,
                address=f"{random.randint(1, 999)} {random.choice(addresses)}",
                medical_notes=random.choice(conditions),
                doctor_id=doctor_choice.id if doctor_choice else None,
                created_by=admin.id
            )
            session.add(patient)
            patients.append(patient)
        
        # Commit patients
        session.commit()
        
        print(f"Seeded {len(doctors)} doctors, {len(receptionists)} receptionists, 1 admin, and {len(patients)} patients")
        print("\nInitial login credentials:")
        print("  Admin: admin / admin123")
        print("  Doctors: sarah123, james123, mary123, peter123, grace123 / doctor123")
        print("  Receptionists: reception1, reception2, reception3 / reception123")

if __name__ == "__main__":
    seed_database()
          