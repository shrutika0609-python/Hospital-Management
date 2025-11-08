from flask import Flask,render_template,redirect,request,session
from models import *
# from datetime import datetime,timedelta                
                           
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///hospital.db'
db.init_app(app)
app.secret_key = 'secret key'                  
      
with app.app_context():
     db.create_all()  
     if not Admin.query.filter_by(username='root').first():       
          admin = Admin(username='root',password='root123')            
          db.session.add(admin)
          db.session.commit()    
     default_departments=[
          {'name':'Cardiology','description':'Heart related treatments'},
          {'name':'Neurology','description':'Nervous system'},
          {'name':'Dermatology','description':'Skin related issues'},
          {'name':'Gynacology','description':'female related issues'}
           ] 
              
     for department in default_departments:   
          if not Department.query.filter_by(name=department['name']).first():
               department=Department(name=department['name'],description=department['description'])
               db.session.add(department)
     db.session.commit()
       
@app.route('/', methods=['GET']) 
def home():     
     return render_template('login.html')

                                   #Common login page for Admin, Doctor and Patient    
@app.route('/login',methods=['POST','GET'])                          
def login():                                    
     if request.method=='POST':                  
          if request.form['usertype']=='Admin':
               username=request.form['username']
               password =request.form['password']               
               admin=Admin.query.filter(Admin.username==username, Admin.password==password).first()  
               session['admin_id'] = admin.id           
               if admin:                    
                    return redirect('/admin/dashboard')
               else:       
                    return render_template('login.html')
              
          elif request.form['usertype'] =='Doctor':   
               username=request.form['username']
               password=request.form['password']
               doctor=Doctor.query.filter(Doctor.username==username,Doctor.password==password).first()
               session['doctor_id']=doctor.id              
               if doctor:                   
                    return redirect('/doctor/dashboard')
               else:
                    return render_template('login.html')
          elif request.form['usertype'] =='Patient':
               username=request.form['username']
               password=request.form['password']
               patient=Patient.query.filter(Patient.username==username,Patient.password==password).first()   
               session['patient_id']=patient.id               
               if patient:            
                        
                    return redirect('/patient/dashboard')
               else:
                    return render_template('login.html')
          else:
               return render_template('login.html')
     else:
          return render_template('login.html')
     
                       #Admin Dashboard  
@app.route('/admin/dashboard', methods=['GET'])          
def admin_dashboard():       
     if 'admin_id' in session:      
          admin=Admin.query.get(session['admin_id'])
          doctors=Doctor.query.all()     
          patients=Patient.query.all()
          departments=Department.query.all()
          total_doctor=Doctor.query.count()
          total_patient=Patient.query.count()
          total_appointment=Appointment.query.count()
          return render_template('admin_dashboard.html',admin=admin,doctors=doctors,patients=patients,departments=departments, total_doctor=total_doctor,total_patient=total_patient,total_appointment=total_appointment,section='home')
     return redirect('/login')

@app.route('/admin/dashboard/viewdoctors',methods=['GET'])
def admin_viewdoctors():   
     if 'admin_id' not in session:
          return redirect('/login')      
     doctors=Doctor.query.all()
     departments=Department.query.all()
     return render_template('admin_dashboard.html',doctors=doctors,departments=departments,section='doctor') 
     
@app.route('/admin/dashboard/viewpatients',methods=['GET'])
def admin_viewpatients():   
     if 'admin_id' not in session:  
        return redirect('/login')    
     patients=Patient.query.all()
     departments=Department.query.all()
     return render_template('admin_dashboard.html',patients=patients,departments=departments,section='patient')
        
@app.route('/admin/dashboard/manageappointments',methods=['GET'])
def admin_appointments():  
     if 'admin_id' not in session:
        return redirect('/login')    
     appointments=Appointment.query.all()
     departments=Department.query.all()
     return render_template('admin_dashboard.html',appointments=appointments,departments=departments,section='appointments')

@app.route('/createdoctor',methods=['GET','POST'])
def admin_createdoctor():   
     if 'admin_id' not in session:               #register doctor
        return redirect('/login') 
     if request.method=='POST':
          username=request.form['username']
          password=request.form['password']   
          specialization=request.form['specialization']
          email=request.form['email']
          department_id=request.form['department_id']
          doctor=Doctor(username=username,password=password,specialization=specialization,email=email,department_id=department_id)
          db.session.add(doctor)
          db.session.commit()             
          return redirect('/admin/dashboard/viewdoctors')
     return render_template('admin_dashboard.html')                  

@app.route('/doctorsearch', methods=['GET', 'POST'])
def doctor_search():
    if 'admin_id' not in session:                  #doctor search 
        return redirect('/login')    
    doctors = Doctor.query.filter_by(status=True)
    if request.method == 'POST':
        filterby = request.form.get('filterby')
        search_term = request.form.get('search_term')
        if filterby == 'username':
            doctors = doctors.filter(Doctor.username.ilike(f'%{search_term}%'))
        elif filterby == 'specialization':
            doctors = doctors.filter(Doctor.specialization.ilike(f'%{search_term}%'))    
    doctors = doctors.all()
    return render_template('admin_dashboard.html', doctors=doctors,section='doctor')

@app.route('/updatedoctor/<int:doctor_id>',methods=['POST'])
def update_doctor(doctor_id):
     if request.method=='POST':                            #edit doctor
          doctor=Doctor.query.get(doctor_id)
          doctor.username = request.form['username']  
          doctor.password = request.form['password']
          doctor.specialization = request.form['specialization']
          doctor.email = request.form['email']
          doctor.department_id = request.form['department_id']     
          db.session.commit()
     return redirect('/admin/dashboard/viewdoctors')   
               
@app.route('/delete_doctor/<int:doctor_id>',methods=['POST'])  
def delete_doctor(doctor_id):
     doctor = Doctor.query.get(doctor_id)
     if doctor:                                        #delete doctor
          db.session.delete(doctor)
          db.session.commit()
     return redirect('/admin/dashboard/viewdoctors')

@app.route('/blacklist_doctor/<int:doctor_id>', methods=['POST'])
def blacklist_doctor(doctor_id):
     doctor=Doctor.query.get(doctor_id)
     if doctor:
          doctor.status=False                           #blacklist doctor
          db.session.commit()
     return redirect('/admin/dashboard/viewdoctors')
   
@app.route('/patientsearch',methods=['GET','POST'])  
def patient_search():
     if 'admin_id' not in session:        
          return redirect('/login')
     patients = Patient.query.filter_by(status=True)
     if request.method == 'POST':                         #patient search
        filterby = request.form.get('filterby')
        search_term = request.form.get('search_term')
        if filterby == 'username':
            patients = patients.filter(Patient.username.ilike(f'%{search_term}%'))
        elif filterby == 'id':
            if search_term.isdigit():    
                patients = patients.filter(Patient.id == int(search_term))
            else:
                patients = patients.filter(Patient.id == -1)   
        elif filterby=='contact':
             patients=patients.filter(Patient.contact.ilike(f'%{search_term}%'))
     patients = patients.all()
     return render_template('admin_dashboard.html', patients=patients,section='patient')

@app.route('/updatepatient/<int:patient_id>',methods=['POST'])  
def update_patient(patient_id):
     if request.method=='POST':
          patient =Patient.query.get(patient_id)
          patient.username = request.form['username']           #update patient
          patient.password = request.form['password']           
          patient.age = request.form['age']
          patient.gender = request.form['gender']
          patient.contact=request.form['contact']  
          patient.email=request.form['email']                                      
          db.session.commit()
     return redirect('/admin/dashboard/viewpatients')   

@app.route('/delete_patient/<int:patient_id>',methods=['POST'])  
def delete_patient(patient_id):
     patient = Patient.query.get(patient_id)
     if patient:   
          db.session.delete(patient)                        #delete patient
          db.session.commit()
     return redirect('/admin/dashboard/viewpatients')

@app.route('/blacklist_patient/<int:patient_id>', methods=['POST'])
def blacklist_patient(patient_id):
     patient=Patient.query.get(patient_id)  
     if patient:
          patient.status=False                                #blacklist patient
          db.session.commit()
     return redirect('/admin/dashboard/viewpatients')
      
@app.route('/complete_appointment/<int:appointment_id>',methods=['POST'])
def complete_appointment(appointment_id):
     appointment=Appointment.query.get(appointment_id)
     if appointment:
          appointment.status='Completed'
          db.session.commit()
     return redirect('/admin/dashboard/manageappointments')

@app.route('/cancel_appointment/<int:appointment_id>',methods=['POST'])
def cancel_appointment(appointment_id):
     appointment=Appointment.query.get(appointment_id)
     if appointment:
          appointment.status='Cancelled'
          db.session.commit()
     return redirect('/admin/dashboard/manageappointments')

@app.route('/delete_appointment/<int:appointment_id>',methods=['POST'])
def delete_appointment(appointment_id):
     appointment=Appointment.query.get(appointment_id)
     if appointment:
          db.session.delete(appointment)
          db.session.commit()
     return redirect('/admin/dashboard/manageappointments')

@app.route('/appointmentsearch', methods=['GET', 'POST'])
def appointment_search():
    if 'admin_id' not in session:                  #doctor search 
        return redirect('/login')   
    status=request.form.get('filterby')
    appointments=Appointment.query.filter_by(status=status).all()
    return render_template('admin_dashboard.html',appointments=appointments,section='appointments')
          
    
@app.route('/adminlogout',methods=['GET'])
def admin_logout():
     session.pop('admin_id',None)                     #admin logout
     return redirect('/login')     
     
@app.route('/patientregister',methods=['GET','POST'])
def patient_signup():          
     if request.method=='POST':    
          username=request.form['username']          
          password=request.form['password'] 
          age=request.form['age']                        #patient register
          gender=request.form['gender']
          contact=request.form['contact']
          email=request.form['email']   
          patient=Patient(username=username,password=password,age=age,gender=gender,contact=contact,email=email)
          db.session.add(patient)
          db.session.commit()
          return redirect('/login')   
     else:     
          return render_template('patient_register.html')
         
    
                                   #Patient Dashboard
@app.route('/patient/dashboard', methods=['GET','POST'])
def patient_dashboard():
     return "hi patient,welcome to dashboard"

@app.route('/doctor/dashboard',methods=['GET','POST'])
def doctor_dashboard():
     return "hi doctor."
    
  
# @app.route('/doctoravailability',methods=['GET'])
# def availability():
#      if request.method == 'GET':
#           slots=["8:00-9:00","9:00-10:00","10:00-11:00"]
#           today= datetime.today()
#           days=[]
#           for i in range(7):
#                date=today+timedelta(date=i)
#                days.append(date)
               
#           availability_dict={}
#           data=Availability.query.all()
#           for a in data:
#                availability_dict[(a.date,a.time)]=a.availability
#           return render_template('doctor_availability.html',slots=slots,days=days,availability_dict=availability_dict)
     
          




if __name__ == '__main__':
    app.run(debug=True)