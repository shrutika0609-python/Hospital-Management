from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Admin(db.Model):
    id=db.Column(db.Integer, primary_key=True,autoincrement=True)
    username=db.Column(db.String(25),unique=True,nullable=False)
    password=db.Column(db.String(15),nullable=False)

class Department(db.Model):
    id=db.Column(db.Integer,primary_key=True,autoincrement=True)
    name=db.Column(db.String(30),unique=True,nullable=False)
    description=db.Column(db.String(60))
    doctors=db.relationship('Doctor',backref='department',lazy=True)
    @property
    def doctors_registered(self):
        return len(self.doctors)  #used to calculate count of doctors in each  department
                                    #cardiology = Department.query.first()
                                      #print(cardiology.doctors_registered)

class Doctor(db.Model):
    id=db.Column(db.Integer,primary_key=True,autoincrement=True)
    username=db.Column(db.String(30),nullable=False)
    specialization=db.Column(db.String(30),nullable=False)
    email=db.Column(db.String(35),unique=True,nullable=False)
    password=db.Column(db.String(15),nullable=False) 
    status = db.Column(db.Boolean, default=True)   
    department_id=db.Column(db.Integer, db.ForeignKey('department.id'))
    appointments=db.relationship('Appointment',backref='doctor',lazy=True)
    availabilities = db.relationship('Availability', backref='doctor', lazy=True)

class Patient(db.Model):  
    id=db.Column(db.Integer,primary_key=True,autoincrement=True)
    username=db.Column(db.String(30),nullable=False)
    password=db.Column(db.String(20),nullable=False)
    status = db.Column(db.Boolean, default=True)
    age=db.Column(db.Integer,nullable=False)
    gender=db.Column(db.String(20),nullable=False)
    contact=db.Column(db.String(24),nullable=False)
    email=db.Column(db.String(20),unique=True,nullable=False)    
    appointments=db.relationship('Appointment',backref='patient',lazy=True)

class Appointment(db.Model):
    id=db.Column(db.Integer,primary_key=True,autoincrement=True)
    patient_id=db.Column(db.Integer,db.ForeignKey("patient.id"),nullable=False)
    doctor_id=db.Column(db.Integer,db.ForeignKey("doctor.id"),nullable=False)
    availability_id=db.Column(db.Integer,db.ForeignKey("availability.id"),nullable=False)
    status=db.Column(db.String(15),nullable=False,default='Booked')  #booked/completed/cancelled
    treatment=db.relationship('Treatment',backref='appointment',uselist=False)#uselist means one-to-one relationship
    


class Treatment(db.Model):
    id=db.Column(db.Integer,primary_key=True,autoincrement=True)
    appointment_id=db.Column(db.Integer,db.ForeignKey("appointment.id"),nullable=False)
    diagnosis=db.Column(db.String(100),nullable=False)
    prescription=db.Column(db.String(100),nullable=False)
    notes=db.Column(db.Text)

class Availability(db.Model):
    id=db.Column(db.Integer,primary_key=True,autoincrement=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.id'), nullable=False)
    date=db.Column(db.Date,nullable=False)
    time=db.Column(db.Time,nullable=False)
    availability=db.Column(db.Boolean,nullable=False,default=False)
    appointments=db.relationship('Appointment',backref='availability',cascade='all,delete-orphan')





    
