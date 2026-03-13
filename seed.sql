-- ============================================================
--  Seed Data — one user per role + supporting records
--  Run AFTER schema.sql
--  Passwords hashed with werkzeug.security.generate_password_hash
--    admin123   → pbkdf2:sha256:...
--    manager123 → pbkdf2:sha256:...
--    doctor123  → pbkdf2:sha256:...
--    lab123     → pbkdf2:sha256:...
-- ============================================================
USE Hospital;

-- ── Users ─────────────────────────────────────────────────────
INSERT INTO users (username, password, role, status) VALUES
('admin',       'pbkdf2:sha256:600000$xQmKL1jA8fRpY2nZ$a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5',   'Admin',       'Active'),
('manager',     'pbkdf2:sha256:600000$yRnLM2kB9gSpZ3oA$b5c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6',   'Manager',     'Active'),
('dr_smith',    'pbkdf2:sha256:600000$zSoMN3lC0hTqA4pB$c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7',   'Doctor',      'Active'),
('lab_jones',   'pbkdf2:sha256:600000$ATpNO4mD1iUrB5qC$d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8',   'Lab_Manager', 'Active'),
('dr_patel',    'pbkdf2:sha256:600000$zSoMN3lC0hTqA4pB$c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7',   'Doctor',      'Active');

-- ── Departments ───────────────────────────────────────────────
INSERT INTO departments (name, description) VALUES
('Cardiology',       'Heart and cardiovascular system'),
('Neurology',        'Brain and nervous system'),
('Orthopedics',      'Bones, joints and muscles'),
('Pathology / Lab',  'Laboratory diagnostics');

-- ── Doctors (linked to user_id 3,5 = dr_smith, dr_patel) ─────
INSERT INTO doctors (user_id, department_id, specialization, phone) VALUES
(3, 1, 'Cardiologist',     '+1-555-0101'),
(5, 2, 'Neurologist',      '+1-555-0102');

-- ── Lab Test Catalog ──────────────────────────────────────────
INSERT INTO lab_test_catalog (test_name, description, normal_range) VALUES
('Complete Blood Count (CBC)',  'Full blood panel',            'Various'),
('Blood Glucose',               'Fasting glucose level',       '70-100 mg/dL'),
('Lipid Panel',                 'Cholesterol and triglycerides','< 200 mg/dL'),
('Urinalysis',                  'Urine chemical analysis',     'Negative'),
('COVID-19 PCR',                'SARS-CoV-2 nucleic acid test','Negative'),
('Thyroid Panel (TSH)',         'Thyroid stimulating hormone', '0.4-4.0 mIU/L');

-- ── Patients ──────────────────────────────────────────────────
INSERT INTO patients (full_name, date_of_birth, gender, phone, address, assigned_doctor_id) VALUES
('Alice Johnson',   '1985-03-14', 'Female', '+1-555-1001', '12 Oak Ave, Springfield', 1),
('Bob Martinez',    '1972-07-22', 'Male',   '+1-555-1002', '45 Pine Rd, Shelbyville', 1),
('Carol White',     '1990-11-05', 'Female', '+1-555-1003', '78 Maple Ln, Capital City', 2),
('David Kim',       '1968-01-30', 'Male',   '+1-555-1004', '9 Elm St, Ogdenville', 2),
('Eva Green',       '2001-06-18', 'Female', '+1-555-1005', '33 Birch Dr, North Haverbrook', 1);

-- ── Patient Lab Records ───────────────────────────────────────
INSERT INTO patient_lab_records (patient_id, test_id, requested_by, result, notes) VALUES
(1, 1, 1, 'Negative', 'CBC within normal limits'),
(2, 2, 1, 'Positive', 'Elevated glucose - follow up required'),
(3, 5, 2, 'Pending',  'Awaiting PCR results'),
(4, 3, 2, 'Pending',  'Lipid panel ordered'),
(5, 4, 1, 'Negative', 'Urinalysis clear');
