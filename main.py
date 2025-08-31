
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email, Length
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///donation_portal.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# User Model
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    user_type = db.Column(db.String(20), nullable=False)  # donor, recipient, hospital
    phone = db.Column(db.String(15))
    address = db.Column(db.Text)

# Donation Model
class Donation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    donation_type = db.Column(db.String(20), nullable=False)  # blood, organ
    blood_type = db.Column(db.String(5))
    organ_type = db.Column(db.String(50))
    status = db.Column(db.String(20), default='available')
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Forms
class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=20)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    user_type = SelectField('User Type', choices=[('donor', 'Donor'), ('recipient', 'Recipient'), ('hospital', 'Hospital')])
    phone = StringField('Phone')
    address = TextAreaField('Address')
    submit = SubmitField('Register')

class DonationForm(FlaskForm):
    donation_type = SelectField('Donation Type', choices=[('blood', 'Blood'), ('organ', 'Organ')])
    blood_type = SelectField('Blood Type', choices=[('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'), ('AB+', 'AB+'), ('AB-', 'AB-'), ('O+', 'O+'), ('O-', 'O-')])
    organ_type = StringField('Organ Type')
    submit = SubmitField('Register Donation')

# Routes
@app.route('/')
def index():
    search = request.args.get('search', '')
    blood_type = request.args.get('blood_type', '')
    donation_type = request.args.get('donation_type', '')
    
    query = Donation.query.filter_by(status='available')
    
    if search:
        query = query.filter(Donation.organ_type.contains(search))
    if blood_type:
        query = query.filter_by(blood_type=blood_type)
    if donation_type:
        query = query.filter_by(donation_type=donation_type)
    
    donations = query.limit(20).all()
    return render_template('index.html', donations=donations)

@app.route('/search')
def search():
    return render_template('search.html')

@app.route('/contact/<int:donation_id>')
@login_required
def contact_donor(donation_id):
    if current_user.user_type == 'donor':
        flash('Donors cannot contact other donors')
        return redirect(url_for('dashboard'))
    
    donation = Donation.query.get_or_404(donation_id)
    donor = User.query.get(donation.donor_id)
    
    return render_template('contact.html', donation=donation, donor=donor)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and check_password_hash(user.password_hash, form.password.data):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid username or password')
    return render_template('login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            password_hash=generate_password_hash(form.password.data),
            user_type=form.user_type.data,
            phone=form.phone.data,
            address=form.address.data
        )
        db.session.add(user)
        db.session.commit()
        flash('Registration successful!')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.user_type == 'donor':
        donations = Donation.query.filter_by(donor_id=current_user.id).all()
    else:
        donations = Donation.query.filter_by(status='available').all()
    return render_template('dashboard.html', donations=donations)

@app.route('/donate', methods=['GET', 'POST'])
@login_required
def donate():
    if current_user.user_type != 'donor':
        flash('Only donors can register donations')
        return redirect(url_for('dashboard'))
    
    form = DonationForm()
    if form.validate_on_submit():
        donation = Donation(
            donor_id=current_user.id,
            donation_type=form.donation_type.data,
            blood_type=form.blood_type.data if form.donation_type.data == 'blood' else None,
            organ_type=form.organ_type.data if form.donation_type.data == 'organ' else None
        )
        db.session.add(donation)
        db.session.commit()
        flash('Donation registered successfully!')
        return redirect(url_for('dashboard'))
    return render_template('donate.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=True)
