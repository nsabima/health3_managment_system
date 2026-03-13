# HealthCare HMS

A modern Hospital Management System built with Python, Flask, SQLAlchemy, MySQL, and Bootstrap 5.

## Features
- **Role-Based Access Control (RBAC)**: secure logins for Admin, Manager, Doctor, and Lab_Manager roles.
- **Admin Module**: Manage system users and departments.
- **Manager Module**: Manage doctors and department resources.
- **Doctor Module**: Register patients, view patient histories, and request lab tests.
- **Lab Manager Module**: Update and manage patient lab records.
- **Modern UI**: Custom CSS with a 60-30-10 color scheme (`#f0f4f8` bg, `#0a4f8f` brand, `#f59e0b` accent).

## Setup Instructions

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Database Setup**
   - Import `schema.sql` into MySQL.
   - Import `seed.sql` to get demo users.
   - Set connection details in `.env`.

3. **Run Application**
   ```bash
   flask run
   ```
