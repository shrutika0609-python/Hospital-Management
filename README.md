##MAD1 PROJECT:
Project in diploma level of IIT Madras Bs degree in Programming and Data Science 

## Table of Contents
- [Introduction](#introduction)
- [Features](#features)
- [Technologies Used](#technologies-used)
- [Database Models](#database-models)
- [Installation](#installation)
- [Usage](#usage)
- [ER Diagram](#er-diagram)

---

## Introduction
The Hospital Management System (HMS) is a web application designed to manage hospital operations efficiently. It connects **Admins, Doctors, and Patients** to handle tasks like doctor management, appointment booking, and treatment tracking. This system helps reduce manual errors, avoid scheduling conflicts, and maintain detailed patient history.

---

## Features
- **Admin:** Add, update, and delete doctor profiles; manage departments; view and manage all appointments; search doctors and patients.
- **Doctor:** View assigned appointments; mark appointments as completed; add diagnosis, prescription, and treatment notes; view patient history.
- **Patient:** Register, log in, and update profile; search doctors by specialization or availability; book, reschedule, or cancel appointments; view appointment and treatment history.
- Role-based dashboards for better user experience.
- Responsive design suitable for both desktop and mobile devices.

---

## Technologies Used
- **Backend:** Flask, SQLAlchemy
- **Frontend:** HTML, CSS, Bootstrap, Jinja2
- **Database:** SQLite
- **Libraries:** Flask-WTF for form handling

---

## Database Models

| Table       | Description                                                                 |
|------------|-----------------------------------------------------------------------------|
| **Admin**  | Stores admin login credentials                                               |
| **Department** | Stores department info; one department can have multiple doctors       |
| **Doctor** | Stores doctor details; one doctor has many appointments and availability    |
| **Patient** | Stores patient details; one patient can have multiple appointments         |
| **Appointment** | Links patients and doctors; stores status (Booked/Completed/Cancelled)|
| **Treatment** | Stores diagnosis, prescription, and notes for each appointment          |
| **Availability** | Stores doctor availability slots; linked to appointments            |

---

## Installation
1. Clone the repository:
2. create a virtual environment
    - python -m venv venv
    - on windows use .\venv\Scripts\activate
3. run the application
   - python app.py
