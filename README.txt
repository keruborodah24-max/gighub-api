SENDIT API LAB SUBMISSION
=========================

Name: [Your Name]
Date: August 9, 2026

SCREENSHOTS INCLUDED:
1. delete document_id.png - DELETE /documents/{id}
2. get document.png - GET /documents
3. get documents_id.png - GET /documents/{id}
4. post dicument upload.png - POST /documents/upload
5. post document_upload.png - POST /documents/upload
6. post login.png - POST /login
7. post register.png - POST /register
8. sendit API swagger_ui.png - Swagger UI

DEFAULT USERS:
- admin / admin123
- manager / manager123
- staff1 / staff123
- staff2 / staff123

EXERCISES COMPLETED:
✅ Exercise 1: Document Search with Filters
✅ Exercise 2: Document Versioning
✅ Exercise 3: Webhook Notification

RUN COMMANDS:
1. docker compose up -d
2. python seeds.py
3. python -m uvicorn main:app --reload
4. Open http://localhost:8000/docs
