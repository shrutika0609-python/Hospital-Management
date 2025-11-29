from flask import Flask,render_template,redirect,request,session,flash
from models import *
from datetime import datetime,timedelta                
                           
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
     predefined_departments=[
          {'name':'Cardiology','description':'The Cardiology Department takes care of patients with heart-related problems.'
          ' It provides services like heart checkups, ECG, and treatment for conditions such as chest pain, '
          'high blood pressure, and heart disease.'},
          {'name':'Neurology','description':'The Neurology Department focuses on disorders of the brain, spine, and nerves.'
          ' It treats conditions like headaches, seizures, strokes, and nerve-related issues using advanced diagnostic tools.'},
          {'name':'Dermatology','description':'The Dermatology Department deals with skin, hair, and nail problems. '
          'It provides treatment for acne, allergies, infections, and other skin concerns, helping patients maintain healthy skin.'},
          {'name':'Gynacology','description':"""The Gynecology Department offers care for women's reproductive health. 
           It provides services such as pregnancy checkups, menstrual issue treatment, and guidance for women’s overall wellness."""},          
           ] 
              
     for department in predefined_departments:   
          if not Department.query.filter_by(name=department['name']).first():
               department=Department(name=department['name'],description=department['description'])
               db.session.add(department)
     db.session.commit()
       
@app.route('/', methods=['GET']) 
def home():     
     return render_template('login.html')

                                      
@app.route('/login',methods=['POST','GET'])                          
def login():                                    
     if request.method=='POST':                  
          if request.form['usertype']=='Admin':
               username=request.form['username']                                   #Common login page for Admin, Doctor and Patient 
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
               doctor=Doctor.query.filter(Doctor.username==username,Doctor.password==password,Doctor.status==True).first()
               session['doctor_id']=doctor.id    
               
               if doctor:                   
                    return redirect('/doctor/dashboard')
               else:
                    return render_template('login.html',message="Invalid credentials")
          elif request.form['usertype'] =='Patient':
               username=request.form['username']
               password=request.form['password']
               patient=Patient.query.filter(Patient.username==username,Patient.password==password,Patient.status==True).first() 
               session['patient_id']=patient.id                                
               if patient:            
                      
                    return redirect('/patient/dashboard')
               else:
                    return render_template('login.html')
          else:
               return render_template('login.html' ,message="Invalid Credentials")
     else:
          return render_template('login.html')
     
                       
@app.route('/admin/dashboard', methods=['GET'])                
def admin_dashboard():      
     if 'admin_id' not in session:
          return redirect('/login')  
     if 'admin_id' in session:      
          admin=Admin.query.get(session['admin_id'])
          doctors=Doctor.query.all()                                               #Admin Dashboard  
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
     doctors=Doctor.query.all()                                       #view doctors in hospital
     departments=Department.query.all()
     return render_template('admin_dashboard.html',doctors=doctors,departments=departments,section='doctor') 
     
@app.route('/admin/dashboard/viewpatients',methods=['GET'])
def admin_viewpatients():   
     if 'admin_id' not in session:        
        return redirect('/login')                                     #view register patients to application 
     patients=Patient.query.all()  
     departments=Department.query.all()        
     return render_template('admin_dashboard.html',patients=patients,departments=departments,section='patient')
        
@app.route('/admin/dashboard/manageappointments',methods=['GET'])
def admin_appointments():     
     if 'admin_id' not in session:
        return redirect('/login')                         #view completed, booked and cancelled appointments 
     appointments=Appointment.query.all()  
     departments=Department.query.all()      
     return render_template('admin_dashboard.html',appointments=appointments,departments=departments,section='appointments')

@app.route('/viewpatientdetails/<int:patient_id>',methods=['GET'])
def patient_details(patient_id):
     if 'admin_id' not in session:
          return redirect('/login')
     patient=Patient.query.get(patient_id)                              #view history of patients 
     departments=Department.query.all()        
     visits = (Appointment.query.join(Availability, Appointment.availability_id == Availability.id)
        .join(Doctor, Appointment.doctor_id == Doctor.id).filter(Appointment.patient_id == patient.id,Appointment.status=='Booked')
        .order_by(Availability.date.desc(), Availability.time.desc())
        .all())   
     appointments=Appointment.query.all()       
     return render_template('patient_history.html',patient=patient,visits=visits,departments=departments,appointments=appointments)            

@app.route('/createdoctor',methods=['GET','POST'])     
def admin_createdoctor():   
     if 'admin_id' not in session:                                               #register doctor in admin dashboard
        return redirect('/login') 
     if request.method=='POST':
          username=request.form['username']
          password=request.form['password']   
          specialization=request.form['specialization']
          description=request.form['description']
          experience=request.form['experience']
          email=request.form['email']
          department_id=request.form['department_id']
          doctor=Doctor(username=username,password=password,specialization=specialization,description=description,experience=experience,email=email,department_id=department_id)
          db.session.add(doctor)
          db.session.commit()             
          return redirect('/admin/dashboard/viewdoctors')
     return render_template('admin_dashboard.html')        

@app.route('/createpatient',methods=['GET','POST'])
def admin_createpatient():   
     if 'admin_id' not in session:               
        return redirect('/login') 
     if request.method=='POST':     
          username=request.form['username']
          password=request.form['password']   
          age=request.form['age']                                        #patient register in admin dashboard 
          gender=request.form['gender']
          contact=request.form['contact']
          email=request.form['email']   
          patient=Patient(username=username,password=password,age=age,gender=gender,contact=contact,email=email)
          db.session.add(patient)
          db.session.commit()             
          return redirect('/admin/dashboard/viewpatients')
     return render_template('admin_dashboard.html')                  

@app.route('/doctorsearch', methods=['GET', 'POST'])
def doctor_search():
    if 'admin_id' not in session:                                               #doctor search 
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
     if request.method=='POST':                                               #edit doctor profile 
          doctor=Doctor.query.get(doctor_id)
          doctor.username = request.form['username']  
          doctor.password = request.form['password']
          doctor.specialization = request.form['specialization']    
          doctor.description=request.form['description']   
          doctor.experience=request.form['experience']  
          doctor.email = request.form['email']
          doctor.department_id = request.form['department_id']       
          db.session.commit()
     return redirect('/admin/dashboard/viewdoctors')   
               
@app.route('/delete_doctor/<int:doctor_id>',methods=['POST'])  
def delete_doctor(doctor_id):
     doctor = Doctor.query.get(doctor_id)
     if doctor:                                                                   #delete doctor
          db.session.delete(doctor)
          db.session.commit()
     return redirect('/admin/dashboard/viewdoctors')

@app.route('/blacklist_doctor/<int:doctor_id>', methods=['POST'])
def blacklist_doctor(doctor_id):
     doctor=Doctor.query.get(doctor_id)
     if doctor:
          doctor.status=False                                                      #blacklist doctor
          db.session.commit()
     return redirect('/admin/dashboard/viewdoctors')
   
@app.route('/patientsearch',methods=['GET','POST'])  
def patient_search():
     if 'admin_id' not in session:        
          return redirect('/login')
     patients = Patient.query.filter_by(status=True)
     if request.method == 'POST':                                                  #patient search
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
          patient.username = request.form['username']                                 #update patient in admin dashboard 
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
          db.session.delete(patient)                                                        #delete patient
          db.session.commit()
     return redirect('/admin/dashboard/viewpatients')

@app.route('/blacklist_patient/<int:patient_id>', methods=['POST'])
def blacklist_patient(patient_id):
     patient=Patient.query.get(patient_id)                                                    #blacklist patient
     if patient:
          patient.status=False                                                                 
          db.session.commit()
     return redirect('/admin/dashboard/viewpatients')
      
@app.route('/complete_appointment/<int:appointment_id>',methods=['POST'])
def complete_appointment(appointment_id):
     appointment=Appointment.query.get(appointment_id)
     if appointment:
          appointment.status='Completed'                                                 #complete appointment button 
          db.session.commit()
     return redirect('/admin/dashboard/manageappointments')

@app.route('/cancel_appointment/<int:appointment_id>',methods=['POST'])
def cancel_appointment(appointment_id):
     appointment=Appointment.query.get(appointment_id)
     if appointment:                                                                    #cancel appointment from admin 
          appointment.status='Cancelled'
          appointment.availability.availability = True 
          db.session.commit()       
     return redirect('/admin/dashboard/manageappointments')

@app.route('/delete_appointment/<int:appointment_id>',methods=['POST'])
def delete_appointment(appointment_id):
     appointment=Appointment.query.get(appointment_id)
     if appointment:                                                                    #delete appointment from admin 
          Treatment.query.filter_by(appointment_id=appointment.id).delete()          
          db.session.delete(appointment)
          db.session.commit()
     return redirect('/admin/dashboard/manageappointments')

@app.route('/appointmentsearch', methods=['GET', 'POST'])
def appointment_search():
    if 'admin_id' not in session:                                                        #appointment search 
        return redirect('/login')          
    status=request.form.get('filterby')
    appointments=Appointment.query.filter_by(status=status).all()
    return render_template('admin_dashboard.html',appointments=appointments,section='appointments')      




@app.route('/adminlogout',methods=['GET'])
def admin_logout():
     session.pop('admin_id',None)                                                               #admin logout
     return redirect('/login')           

#everything above is related to admin dashboard --------------------------------------------------------------------------------
#----------------------------------------------------------------------------------------------------------------------------------

# below is releated to patient dashboard 

@app.route('/patientregister',methods=['GET','POST'])  
def patient_signup():            
     if request.method=='POST':    
          username=request.form['username']          
          password=request.form['password'] 
          age=request.form['age']                                                                       #patient register
          gender=request.form['gender']
          contact=request.form['contact']
          email=request.form['email']   
          patient=Patient(username=username,password=password,age=age,gender=gender,contact=contact,email=email)
          db.session.add(patient)
          db.session.commit()
          return redirect('/login')   
     else:     
          return render_template('patient_register.html')
         
    
                                                         
@app.route('/patient/dashboard', methods=['GET'])
def patient_dashboard():                                                  # patient dashboard 
     if 'patient_id' not in session:     
        return redirect('/login')         
     patient=Patient.query.get(session['patient_id'])                      
     departments=Department.query.all()      
     upcoming_appointment = Appointment.query.join(Availability).filter(Appointment.patient_id == patient.id,
        Appointment.status != 'Cancelled',Appointment.status !='Completed').all()
     
     return render_template('patient_dashboard.html',patient=patient,departments=departments,upcoming_appointment=upcoming_appointment,section='home')
   
@app.route('/patient/dashboard/department',methods=['GET','POST'])
def patient_department():    
     if 'patient_id' not in session:                     
          return redirect('/login')                                   #view available departments in hospital and doctors in each department 
     patient = Patient.query.get(session['patient_id'])
     departments=Department.query.all()  
     doctor = Doctor.query.get(request.args.get('doctor_id', type=int))
     doctors = Doctor.query.filter_by(status=True).all()
     department_doctors={}      
     for department in departments:
          department_doctors[department.id]=Doctor.query.filter_by(department_id=department.id,status=True).all()
     return render_template('patient_dashboard.html',patient=patient,doctor=doctor,doctors=doctors,departments=departments,department_doctors=department_doctors,section='department')
            
@app.route('/patient/dashboard/book/<int:doctor_id>', methods=['GET','POST'])
def patient_book(doctor_id):
     if 'patient_id' not in session:
        return redirect('/login')
     patient = Patient.query.get(session['patient_id'])      
     doctor = Doctor.query.get(doctor_id)  

     if request.method=='POST':
          availability_id=request.form.get('availability_id')         
          selected_slot = Availability.query.get(availability_id)
          if selected_slot and selected_slot.availability:                             #book slot of available doctor 
               patient_id = session['patient_id']
               appointment=Appointment(availability_id=availability_id,patient_id=patient_id,doctor_id=doctor_id)
               selected_slot.availability=False
               db.session.add(appointment)
               db.session.commit()
          return redirect(f'/patient/dashboard/book/{doctor_id}')     
     available_slots=Availability.query.filter_by(doctor_id=doctor_id,availability=True).all()
     return render_template('patient_dashboard.html',patient=patient,doctor=doctor,slots=available_slots,section='book')

@app.route('/patient/dashboard/history',methods=['GET'])     
def patient_history():         
     if 'patient_id' not in session:            
          return redirect('/login')  
     patient=Patient.query.get(session['patient_id'])                                        #view history of patients 
     departments=Department.query.all()        
     visits = (Appointment.query.join(Availability, Appointment.availability_id == Availability.id)
        .join(Doctor, Appointment.doctor_id == Doctor.id).filter(Appointment.patient_id == patient.id,Appointment.status=='Completed')
        .order_by(Availability.date.desc(), Availability.time.desc())
        .all())
     return render_template('patient_dashboard.html',patient=patient,visits=visits,departments=departments,section='history')            

@app.route('/editpatient/<int:patient_id>',methods=['POST'])  
def edit_patient(patient_id):
     if request.method=='POST':
          patient =Patient.query.get(patient_id)
          patient.username = request.form['username']                                       #update patient profile
          patient.password = request.form['password']           
          patient.age = request.form['age']
          patient.gender = request.form['gender']
          patient.contact=request.form['contact']  
          patient.email=request.form['email']                                          
          db.session.commit()
     return redirect('/patient/dashboard')  

@app.route('/cancelappointment/<int:appointment_id>',methods=['POST'])
def cancel_patientappointment(appointment_id):
     appointment=Appointment.query.get(appointment_id)
     if appointment:
          appointment.status='Cancelled'                                 #cancel appointment from patient dashboard 
          appointment.availability.availability = True 
          db.session.commit()
     return redirect('/patient/dashboard')

@app.route('/patientlogout',methods=['GET'])
def patient_logout():
     session.pop('patient_id',None)                                                   #patient logout
     return redirect('/login')

# above was everything related to patient dashboard ---------------------------------------------------------------------------
#-----------------------------------------------------------------------------------------------------------------------------

# below is doctor dashboard 

@app.route('/doctor/dashboard',methods=['GET','POST'])   
def doctor_dashboard():
     if 'doctor_id' not in session:                             #doctor dashboard 
          return redirect('/login')      
     doctor=Doctor.query.get(session['doctor_id'])          
     departments=Department.query.all()          
     upcoming_appointment =Appointment.query.join(Availability).filter(Appointment.doctor_id==doctor.id,Appointment.status !='Cancelled').all()
     return render_template('doctor_dashboard.html',doctor=doctor,departments=departments,upcoming_appointment=upcoming_appointment,section='home')  

@app.route('/doctor/dashboard/availability',methods=['GET','POST'])
def doctor_availability():
     doctor_id = session['doctor_id']                                  #doctor availability for next seven days 
     today=datetime.today()   
     slots=["9-10","10-11","11-12","4-5","5-6","6-7","7-8","8-9"]
     next_week=[(today + timedelta(days=i)).strftime("%d-%m-%y") for i in range(7)]     
     if request.method=='POST':
          Availability.query.filter_by(doctor_id=doctor_id).delete()
          today=datetime.today()
          slots=["9-10","10-11","11-12","4-5","5-6","6-7","7-8","8-9"]
          for i in range(7):   
               date_available=(today+timedelta(days=i)).strftime("%d-%m-%y")
               for slot in slots:   
                    key=f"{date_available}_{slot}"
                    is_available=key in request.form   
                    db.session.add(Availability(date=date_available,doctor_id=doctor_id,time=slot,availability=is_available))
          db.session.commit()
          return redirect('/doctor/dashboard/availability')        
     data=Availability.query.filter_by(doctor_id=doctor_id).all() 
     availability_dict={(a.date,a.time):a.availability for a in data}
     return render_template('doctor_availability.html',days=next_week,slots=slots,availability_dict=availability_dict,section='availability') 

@app.route('/doctor/dashboard/assignedpatients',methods=['GET'])
def patient_assigned():   
     if 'doctor_id' not in session:
          return redirect("/login")
     doctor=Doctor.query.get(session['doctor_id'])                    #view assigned patient details 
     departments=Department.query.all()
     assigned_patients=Patient.query.join(Appointment).filter(Appointment.doctor_id==doctor.id,Appointment.status=='Booked').all()
     return render_template('doctor_dashboard.html',doctor=doctor,departments=departments,assigned_patients=assigned_patients,section='assigned_patients')

@app.route('/update_patient_history/<int:appointment_id>',methods=['POST'])
def update_patient_history(appointment_id):
     appointment =Appointment.query.get(appointment_id)
     if appointment:                
          notes=request.form.get('notes')
          diagnosis=request.form.get('diagnosis')                          #update patient history 
          prescription=request.form.get('prescription')
          if appointment.treatment:   
               appointment.treatment.diagnosis=diagnosis
               appointment.treatment.prescription=prescription
               appointment.treatment.notes=notes
          else:
               db.session.add(Treatment(appointment_id=appointment.id,diagnosis=diagnosis,prescription=prescription,notes=notes))
          db.session.commit()
     return redirect('/doctor/dashboard')  
     
@app.route('/complete_appointment_patient/<int:appointment_id>',methods=['POST'])
def complete_appointment_patient(appointment_id):
     appointment=Appointment.query.get(appointment_id)
     if appointment:
          appointment.status='Completed'                                     #complete appointment button 
          db.session.commit()
     return redirect('/doctor/dashboard')

@app.route('/cancel_appointment/<int:appointment_id>',methods=['POST'])
def cancel_doctorappointment(appointment_id):
     appointment=Appointment.query.get(appointment_id)   
     if appointment:
          appointment.status='Cancelled'
          appointment.availability.availability = True                           #cancel appointment 
          db.session.commit()
     return redirect('/doctor/dashboard')

@app.route('/doctorlogout',methods=['GET'])                                         #doctor logout 
def doctor_logout():  
     session.pop('admin_id',None)
     return redirect('/login')           
     
@app.route('/viewpatientdetails_doctor/<int:patient_id>',methods=['GET'])
def patient_details_doctor (patient_id):
     if 'doctor_id' not in session:
          return redirect('/login')
     patient=Patient.query.get(patient_id)                              #view history of patients 
     departments=Department.query.all()        
     visits = (Appointment.query.join(Availability, Appointment.availability_id == Availability.id)
        .join(Doctor, Appointment.doctor_id == Doctor.id).filter(Appointment.patient_id == patient.id,Appointment.status=='Completed')
        .order_by(Availability.date.desc(), Availability.time.desc())
        .all())   
     appointments=Appointment.query.all()       
     return render_template('doctor_patienthistory.html',patient=patient,visits=visits,departments=departments,appointments=appointments)            

if __name__ == '__main__':   
    app.run(debug=True)   