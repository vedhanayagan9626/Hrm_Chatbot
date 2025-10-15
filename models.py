from sqlalchemy import (
    Column, Integer, String, Numeric, Date, Time, ForeignKey, CheckConstraint, Text
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class Department(Base):
    __tablename__ = "Departments"
    DepartmentID = Column(Integer, primary_key=True, autoincrement=True)
    DepartmentName = Column(String(100), nullable=False)
    Location = Column(String(100))
    ManagerID = Column(Integer, ForeignKey('Employees.EmployeeID', ondelete='SET NULL'))
    manager = relationship("Employee", foreign_keys=[ManagerID], backref="managed_department")
    employees = relationship("Employee", back_populates="department")


class Job(Base):
    __tablename__ = "Jobs"
    JobID = Column(Integer, primary_key=True, autoincrement=True)
    JobTitle = Column(String(100), nullable=False)
    MinSalary = Column(Numeric(10,2))
    MaxSalary = Column(Numeric(10,2))
    employees = relationship("Employee", back_populates="job")


class Employee(Base):
    __tablename__ = "Employees"
    EmployeeID = Column(Integer, primary_key=True, autoincrement=True)
    FirstName = Column(String(50), nullable=False)
    LastName = Column(String(50), nullable=False)
    Gender = Column(String(10), CheckConstraint("Gender IN ('Male','Female','Other')"))
    DateOfBirth = Column(Date)
    Email = Column(String(100), unique=True)
    Phone = Column(String(20))
    HireDate = Column(Date)
    DepartmentID = Column(Integer, ForeignKey('Departments.DepartmentID', ondelete='SET NULL'))
    JobID = Column(Integer, ForeignKey('Jobs.JobID', ondelete='SET NULL'))
    ManagerID = Column(Integer, ForeignKey('Employees.EmployeeID', ondelete='SET NULL'))
    Status = Column(String(10), CheckConstraint("Status IN ('Active','Inactive')"), default='Active')

    department = relationship("Department", back_populates="employees", foreign_keys=[DepartmentID])
    job = relationship("Job", back_populates="employees")
    manager = relationship("Employee", remote_side=[EmployeeID], backref="subordinates")
    salaries = relationship("Salary", back_populates="employee")
    attendance_records = relationship("Attendance", back_populates="employee")
    leave_requests = relationship("LeaveRequest", back_populates="employee")
    performance_reviews = relationship("Performance", back_populates="employee")
    payrolls = relationship("Payroll", back_populates="employee")
    user_account = relationship("User", back_populates="employee", uselist=False)


class Salary(Base):
    __tablename__ = "Salaries"
    SalaryID = Column(Integer, primary_key=True, autoincrement=True)
    EmployeeID = Column(Integer, ForeignKey('Employees.EmployeeID', ondelete='CASCADE'))
    BasicSalary = Column(Numeric(10,2))
    Allowances = Column(Numeric(10,2))
    Deductions = Column(Numeric(10,2))
    EffectiveFrom = Column(Date)
    employee = relationship("Employee", back_populates="salaries")


class Attendance(Base):
    __tablename__ = "Attendance"
    AttendanceID = Column(Integer, primary_key=True, autoincrement=True)
    EmployeeID = Column(Integer, ForeignKey('Employees.EmployeeID', ondelete='CASCADE'))
    AttendanceDate = Column(Date, nullable=False)
    CheckIn = Column(Time)
    CheckOut = Column(Time)
    Status = Column(String(20), CheckConstraint("Status IN ('Present','Absent','Leave','Half Day')"), default='Present')
    employee = relationship("Employee", back_populates="attendance_records")


class LeaveRequest(Base):
    __tablename__ = "LeaveRequests"
    LeaveID = Column(Integer, primary_key=True, autoincrement=True)
    EmployeeID = Column(Integer, ForeignKey('Employees.EmployeeID', ondelete='CASCADE'))
    LeaveType = Column(String(20), CheckConstraint("LeaveType IN ('Sick','Casual','Paid','Unpaid')"))
    StartDate = Column(Date)
    EndDate = Column(Date)
    Reason = Column(Text)
    Status = Column(String(20), CheckConstraint("Status IN ('Pending','Approved','Rejected')"), default='Pending')
    employee = relationship("Employee", back_populates="leave_requests")


class Performance(Base):
    __tablename__ = "Performance"
    PerformanceID = Column(Integer, primary_key=True, autoincrement=True)
    EmployeeID = Column(Integer, ForeignKey('Employees.EmployeeID', ondelete='CASCADE'))
    ReviewPeriod = Column(String(50))
    Rating = Column(Numeric(3,2))
    Comments = Column(Text)
    ReviewedBy = Column(Integer, ForeignKey('Employees.EmployeeID', ondelete='SET NULL'))
    employee = relationship("Employee", back_populates="performance_reviews", foreign_keys=[EmployeeID])
    reviewer = relationship("Employee", foreign_keys=[ReviewedBy], backref="reviews_given")


class Payroll(Base):
    __tablename__ = "Payroll"
    PayrollID = Column(Integer, primary_key=True, autoincrement=True)
    EmployeeID = Column(Integer, ForeignKey('Employees.EmployeeID', ondelete='CASCADE'))
    PayMonth = Column(String(20))
    GrossPay = Column(Numeric(10,2))
    NetPay = Column(Numeric(10,2))
    PaymentDate = Column(Date)
    employee = relationship("Employee", back_populates="payrolls")


class User(Base):
    __tablename__ = "Users"
    UserID = Column(Integer, primary_key=True, autoincrement=True)
    EmployeeID = Column(Integer, ForeignKey('Employees.EmployeeID', ondelete='CASCADE'))
    Username = Column(String(50), unique=True)
    PasswordHash = Column(String(255))
    Role = Column(String(20), CheckConstraint("Role IN ('Admin','HR','Manager','Employee')"), default='Employee')
    employee = relationship("Employee", back_populates="user_account")
