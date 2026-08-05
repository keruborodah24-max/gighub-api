from database.session import engine
from models.user import User
from models.patient import Patient
from auth import hash_password
from sqlmodel import Session, SQLModel, select
from datetime import datetime, timedelta
import random

print("Starting seed...")

# Create tables if they don't exist
SQLModel.metadata.create_all(engine)
print("Tables ready")

with Session(engine) as session:
    print("Checking existing data...")
    
    # Check existing users
    existing_users = session.exec(select(User)).all()
    existing_usernames = [u.username for u in existing_users]
    
    # Create admin if not exists
    if "admin" not in existing_usernames:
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
        print("Created admin")
    else:
        admin = session.exec(select(User).where(User.username == "admin")).first()
        print("Admin already exists")
    
    # Create doctors if they don't exist
    doctor_data = [
        ("sarah123", "sarah@clinicguard.com", "Dr. Sarah"),
        ("james123", "james@clinicguard.com", "Dr. James"),
        ("mary123", "mary@clinicguard.com", "Dr. Mary"),
        ("peter123", "peter@clinicguard.com", "Dr. Peter"),
        ("grace123", "grace@clinicguard.com", "Dr. Grace")
    ]
    
    doctors = []
    for username, email, full_name in doctor_data:
        if username not in existing_usernames:
            doctor = User(
                username=username,
                email=email,
                hashed_password=hash_password("doctor123"),
                full_name=full_name,
                role="doctor",
                is_active=True
            )
            session.add(doctor)
            session.commit()
            doctors.append(doctor)
            print(f"Created doctor: {username}")
        else:
            doctor = session.exec(select(User).where(User.username == username)).first()
            doctors.append(doctor)
            print(f"Doctor already exists: {username}")
    
    # Create receptionists if they don't exist
    receptionist_data = [
        ("reception1", "reception1@clinicguard.com", "Alice Johnson"),
        ("reception2", "reception2@clinicguard.com", "Bob Williams"),
        ("reception3", "reception3@clinicguard.com", "Carol Davis")
    ]
    
    for username, email, full_name in receptionist_data:
        if username not in existing_usernames:
            receptionist = User(
                username=username,
                email=email,
                hashed_password=hash_password("reception123"),
                full_name=full_name,
                role="receptionist",
                is_active=True
            )
            session.add(receptionist)
            session.commit()
            print(f"Created receptionist: {username}")
        else:
            print(f"Receptionist already exists: {username}")
    
    # Check patient count
    patient_count = session.exec(select(Patient)).all()
    print(f"Current patient count: {len(patient_count)}")
    
    if len(patient_count) < 30:
        print("Creating additional patients...")
        
        # Create 30 patients if less than 30 exist
        first_names = ["John", "Jane", "Michael", "Sarah", "David", "Emma", "William", "Olivia", "James", "Sophia"]
        last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez"]
        conditions = ["Routine checkup", "Fever", "Headache", "Back pain", "Hypertension", 
                     "Diabetes check", "Pregnancy follow-up", "Asthma", "Allergies", "Skin rash"]
        addresses = ["Moi Ave", "Kenyatta Blvd", "Mama Ngina St", "Uhuru Hwy", "Koinange St"]
        
        for i in range(30 - len(patient_count)):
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
        
        session.commit()
        print("Created additional patients!")
    
    # Show final count
    final_users = session.exec(select(User)).all()
    final_patients = session.exec(select(Patient)).all()
    
    print(f"\n✅ Database seeded successfully!")
    print(f"   - {len([u for u in final_users if u.role == 'admin'])} Admin")
    print(f"   - {len([u for u in final_users if u.role == 'doctor'])} Doctors")
    print(f"   - {len([u for u in final_users if u.role == 'receptionist'])} Receptionists")
    print(f"   - {len(final_patients)} Patients")
    print("\n🔑 Login Credentials:")
    print("   Admin: admin / admin123")
    print("   Doctors: sarah123, james123, mary123, peter123, grace123 / doctor123")
    print("   Receptionists: reception1, reception2, reception3 / reception123")

print("Seed complete!")