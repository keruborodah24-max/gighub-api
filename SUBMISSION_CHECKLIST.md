&#x20;Submission Checklist - ClinicGuard API



&#x20;Project Information

\-Project: Lab 8: Authorization \& Rate Limiting

\-API Name: ClinicGuard Patient Management API

\-Student: Rodah Kerubo

\-Registration no:C027-01-0916/2024

\- Date: August 2026



&#x20;Part 1: Project Setup ✅

\-  File structure created (main.py, models/, database/, etc.)

\-  Docker Compose configured for PostgreSQL

\-  Environment variables set (.env file)

\-  All dependencies installed (requirements.txt)



&#x20;Part 2: Models and Database ✅

\-  User model created with all fields

\-  Patient model created with all fields

\-  Database session configured

\-  Tables created successfully in PostgreSQL



&#x20;Part 3: Authentication ✅

\-  Password hashing with bcrypt implemented

\-  JWT token creation and verification

\-  Login endpoint working

\-  Register endpoint working

\-  Role-based dependencies (Admin, Doctor, Receptionist)



&#x20;Part 4: Core Endpoints ✅

\-  POST /patients - Create patient (201 Created)

\- GET /patients - List patients (200 OK)

\-  GET /patients/{id} - Get patient by ID (200 OK)

\-  PATCH /patients/{id} - Update patient (200 OK)

\-  DELETE /patients/{id} - Delete patient (200 OK)

\-  Rate limiting implemented on all endpoints



&#x20;Part 5: Admin Endpoints ✅

\-  GET /users - List all users (Admin only)

\-  GET /users/{id} - Get user by ID (Admin only)

\-  PATCH /users/{id}/role - Update user role (Admin only)

\-  PATCH /users/{id}/activate - Toggle user status (Admin only)



&#x20;Part 6: Extra Features (Exercises) ✅

\- Audit Log implementation

\- Patient Assignment Workflow (claim/unassign)

\-  Secure Patient Search



&#x20;Part 7: Testing ✅

\-  All endpoints tested in Swagger UI

\-  Authentication tested (login/register)

\-  Role-based access tested (Admin, Doctor, Receptionist)

\-  Rate limiting tested (429 response)

\-  Screenshots captured for all endpoints



&#x20;Part 8: Submission Materials ✅

\-  Screenshots organized in screenshots/ folder

\-  Code files collected in code/ folder

\-  README.md created with documentation

\-  SUBMISSION\_CHECKLIST.md created (this file)

\-  SUMMARY.txt created

\-  ZIP file created: ClinicGuard\_Submission\_FINAL.zip



&#x20;Test Results Summary

\- Authentication: ✅ Working

\- Authorization:✅ Role-based access enforced

\- Rate Limiting: ✅ Active (429 response)

\- CRUD Operations:✅ All working

\- Search:\*\* ✅ Functional

\- Patient Assignment: ✅ Working

\- Admin Functions: ✅ Working



&#x20;Default Test Credentials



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



