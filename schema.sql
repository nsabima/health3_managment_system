-- ============================================================
--  Hospital Management System — Database Schema
--  Database: Hospital
-- ============================================================

CREATE DATABASE IF NOT EXISTS Hospital
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
USE Hospital;

-- ── 1. Users ─────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    user_id   INT AUTO_INCREMENT PRIMARY KEY,
    username  VARCHAR(100) NOT NULL UNIQUE,
    password  VARCHAR(255) NOT NULL,
    role      ENUM('Admin','Manager','Doctor','Lab_Manager') NOT NULL,
    status    ENUM('Active','Inactive') DEFAULT 'Active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ── 2. Departments ───────────────────────────────────────────
CREATE TABLE IF NOT EXISTS departments (
    department_id   INT AUTO_INCREMENT PRIMARY KEY,
    name            VARCHAR(150) NOT NULL UNIQUE,
    description     TEXT,
    head_doctor_id  INT DEFAULT NULL,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ── 3. Doctors ───────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS doctors (
    doctor_id       INT AUTO_INCREMENT PRIMARY KEY,
    user_id         INT NOT NULL,
    department_id   INT DEFAULT NULL,
    specialization  VARCHAR(150),
    phone           VARCHAR(20),
    CONSTRAINT fk_doctor_user  FOREIGN KEY (user_id)       REFERENCES users(user_id)       ON DELETE CASCADE,
    CONSTRAINT fk_doctor_dept  FOREIGN KEY (department_id) REFERENCES departments(department_id) ON DELETE SET NULL
);

-- back-fill head_doctor FK after doctors table exists
ALTER TABLE departments
    ADD CONSTRAINT fk_dept_head
    FOREIGN KEY (head_doctor_id) REFERENCES doctors(doctor_id) ON DELETE SET NULL;

-- ── 4. Patients ──────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS patients (
    patient_id          INT AUTO_INCREMENT PRIMARY KEY,
    full_name           VARCHAR(200) NOT NULL,
    date_of_birth       DATE,
    gender              ENUM('Male','Female','Other') DEFAULT 'Other',
    phone               VARCHAR(20),
    address             TEXT,
    assigned_doctor_id  INT DEFAULT NULL,
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_patient_doctor FOREIGN KEY (assigned_doctor_id) REFERENCES doctors(doctor_id) ON DELETE SET NULL
);

-- ── 5. Lab Test Catalog ──────────────────────────────────────
CREATE TABLE IF NOT EXISTS lab_test_catalog (
    test_id      INT AUTO_INCREMENT PRIMARY KEY,
    test_name    VARCHAR(200) NOT NULL UNIQUE,
    description  TEXT,
    normal_range VARCHAR(100)
);

-- ── 6. Patient Lab Records ───────────────────────────────────
CREATE TABLE IF NOT EXISTS patient_lab_records (
    record_id    INT AUTO_INCREMENT PRIMARY KEY,
    patient_id   INT NOT NULL,
    test_id      INT NOT NULL,
    requested_by INT NOT NULL,       -- doctor_id
    result       ENUM('Positive','Negative','Pending') DEFAULT 'Pending',
    notes        TEXT,
    requested_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at   DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_plr_patient FOREIGN KEY (patient_id)   REFERENCES patients(patient_id) ON DELETE CASCADE,
    CONSTRAINT fk_plr_test    FOREIGN KEY (test_id)      REFERENCES lab_test_catalog(test_id) ON DELETE CASCADE,
    CONSTRAINT fk_plr_doctor  FOREIGN KEY (requested_by) REFERENCES doctors(doctor_id) ON DELETE CASCADE
);
