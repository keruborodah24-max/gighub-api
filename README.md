&#x20;ClinicGuard Patient Management API



&#x20;Overview

A secure patient management API with role-based access control (RBAC) and rate limiting for Dr. Sarah's clinic in Nairobi.



&#x20;Features

\- 🔐 JWT Authentication with bcrypt password hashing

\- 👤 Role-Based Access Control (Admin, Doctor, Receptionist)

\- 🚦 Rate Limiting on all endpoints

\- 📊 Patient CRUD Operations

\- 🔍 Patient Search functionality

\- 📋 Patient Assignment Workflow

\- 👥 User Management (Admin only)

\- 📝 Audit Logging



&#x20;Technology Stack

\- \*\*Framework:\*\* FastAPI

\- \*\*Database:\*\* PostgreSQL (Docker)

\- \*\*ORM:\*\* SQLModel

\- \*\*Authentication:\*\* JWT with python-jose

\- \*\*Password Hashing:\*\* bcrypt

\- \*\*Rate Limiting:\*\* slowapi

\- \*\*Containerization:\*\* Docker



&#x20;Default Users



| Username | Password | Role |

|----------|----------|------|

| admin | admin123 | Admin |

| sarah123 | doctor123 | Doctor |

| james123 | doctor123 | Doctor |

| mary123 | doctor123 | Doctor |

| peter123 | doctor123 | Doctor |

| grace123 | doctor123 | Doctor |

| reception1 | reception123 | Receptionist |

| reception2 | reception123 | Receptionist |

| reception3 | reception123 | Receptionist |



&#x20;API Endpoints



&#x20;Authentication

\- `POST /register` - Register new user

\- `POST /login` - Login and get JWT token



&#x20;Patients (Receptionist+)

\- `GET /patients` - List all patients

\- `POST /patients` - Create patient

\- `GET /patients/{id}` - Get patient by ID

\- `PATCH /patients/{id}` - Update patient (Doctor+)

\- `DELETE /patients/{id}` - Delete patient (Admin only)



&#x20;Patient Features (Doctor+)

\- `GET /patients/search?q=` - Search patients

\- `GET /patients/unassigned` - Get unassigned patients

\- `PATCH /patients/{id}/claim` - Claim patient

\- `PATCH /patients/{id}/unassign` - Unassign patient



&#x20;Admin Only

\- `GET /users` - List all users

\- `GET /users/{id}` - Get user by ID

\- `PATCH /users/{id}/role` - Update user role

\- `PATCH /users/{id}/activate` - Toggle user status



&#x20;Setup Instructions



&#x20;1. Install Dependencies



pip install -r requirements.txt

