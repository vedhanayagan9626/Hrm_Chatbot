-- ==========================
-- DATABASE: HRM_System
-- ==========================

-- You can create and connect to the database like this:
-- CREATE DATABASE HRM_System;
-- \c HRM_System;

-- ==========================
-- 1. Departments Table
-- ==========================
CREATE TABLE Departments (
    DepartmentID SERIAL PRIMARY KEY,
    DepartmentName VARCHAR(100) NOT NULL,
    Location VARCHAR(100),
    ManagerID INT
);

-- ==========================
-- 2. Jobs Table
-- ==========================
CREATE TABLE Jobs (
    JobID SERIAL PRIMARY KEY,
    JobTitle VARCHAR(100) NOT NULL,
    MinSalary NUMERIC(10,2),
    MaxSalary NUMERIC(10,2)
);

-- ==========================
-- 3. Employees Table
-- ==========================
CREATE TABLE Employees (
    EmployeeID SERIAL PRIMARY KEY,
    FirstName VARCHAR(50) NOT NULL,
    LastName VARCHAR(50) NOT NULL,
    Gender VARCHAR(10) CHECK (Gender IN ('Male', 'Female', 'Other')),
    DateOfBirth DATE,
    Email VARCHAR(100) UNIQUE,
    Phone VARCHAR(20),
    HireDate DATE,
    DepartmentID INT REFERENCES Departments(DepartmentID) ON DELETE SET NULL,
    JobID INT REFERENCES Jobs(JobID) ON DELETE SET NULL,
    ManagerID INT REFERENCES Employees(EmployeeID) ON DELETE SET NULL,
    Status VARCHAR(10) CHECK (Status IN ('Active', 'Inactive')) DEFAULT 'Active'
);

-- Add Manager reference in Departments (after Employees creation)
ALTER TABLE Departments
ADD CONSTRAINT fk_department_manager
FOREIGN KEY (ManagerID)
REFERENCES Employees(EmployeeID)
ON DELETE SET NULL;

-- ==========================
-- 4. Salaries Table
-- ==========================
CREATE TABLE Salaries (
    SalaryID SERIAL PRIMARY KEY,
    EmployeeID INT REFERENCES Employees(EmployeeID) ON DELETE CASCADE,
    BasicSalary NUMERIC(10,2),
    Allowances NUMERIC(10,2),
    Deductions NUMERIC(10,2),
    EffectiveFrom DATE
);

-- ==========================
-- 5. Attendance Table
-- ==========================
CREATE TABLE Attendance (
    AttendanceID SERIAL PRIMARY KEY,
    EmployeeID INT REFERENCES Employees(EmployeeID) ON DELETE CASCADE,
    AttendanceDate DATE NOT NULL,
    CheckIn TIME,
    CheckOut TIME,
    Status VARCHAR(20) CHECK (Status IN ('Present', 'Absent', 'Leave', 'Half Day')) DEFAULT 'Present'
);

-- ==========================
-- 6. LeaveRequests Table
-- ==========================
CREATE TABLE LeaveRequests (
    LeaveID SERIAL PRIMARY KEY,
    EmployeeID INT REFERENCES Employees(EmployeeID) ON DELETE CASCADE,
    LeaveType VARCHAR(20) CHECK (LeaveType IN ('Sick', 'Casual', 'Paid', 'Unpaid')),
    StartDate DATE,
    EndDate DATE,
    Reason TEXT,
    Status VARCHAR(20) CHECK (Status IN ('Pending', 'Approved', 'Rejected')) DEFAULT 'Pending'
);

-- ==========================
-- 7. Performance Table
-- ==========================
CREATE TABLE Performance (
    PerformanceID SERIAL PRIMARY KEY,
    EmployeeID INT REFERENCES Employees(EmployeeID) ON DELETE CASCADE,
    ReviewPeriod VARCHAR(50),
    Rating NUMERIC(3,2),
    Comments TEXT,
    ReviewedBy INT REFERENCES Employees(EmployeeID) ON DELETE SET NULL
);

-- ==========================
-- 8. Payroll Table
-- ==========================
CREATE TABLE Payroll (
    PayrollID SERIAL PRIMARY KEY,
    EmployeeID INT REFERENCES Employees(EmployeeID) ON DELETE CASCADE,
    PayMonth VARCHAR(20),
    GrossPay NUMERIC(10,2),
    NetPay NUMERIC(10,2),
    PaymentDate DATE
);

-- ==========================
-- 9. Users Table
-- ==========================
CREATE TABLE Users (
    UserID SERIAL PRIMARY KEY,
    EmployeeID INT REFERENCES Employees(EmployeeID) ON DELETE CASCADE,
    Username VARCHAR(50) UNIQUE,
    PasswordHash VARCHAR(255),
    Role VARCHAR(20) CHECK (Role IN ('Admin', 'HR', 'Manager', 'Employee')) DEFAULT 'Employee'
);
