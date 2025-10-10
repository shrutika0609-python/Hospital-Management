from flask import Flask,jsonify,request,render_template,redirect
from models import *
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///hospital.db'
db.init_app(app)

with app.app_context():
     db.create_all()

     
     
     


        
        
if __name__ == '__main__':
    app.run(debug=True)