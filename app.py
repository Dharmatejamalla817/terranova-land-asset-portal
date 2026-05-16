from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
import datetime

app = Flask(__name__)

# Configure the database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///business.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Updated Database Blueprint with Session Memory Slot
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(80), nullable=False)
    guest_data = db.Column(db.Text, nullable=True) # Stores what they did before registering!
# Land Plot Database Schema
class Plot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    plot_number = db.Column(db.String(10), unique=True, nullable=False)
    dimensions = db.Column(db.String(50), nullable=False)      # e.g., "50x100 sq ft"
    zoning_type = db.Column(db.String(50), nullable=False)     # e.g., "Residential / Commercial"
    price_tier = db.Column(db.Integer, nullable=False)         # e.g., 45000
    is_available = db.Column(db.Boolean, default=True)
# Create tables automatically
with app.app_context():
    db.create_all()

# --- THE NEW REGISTRATION LOGIC ---
@app.route("/register", methods=["POST"])
def register_user():
    data = request.get_json()
    
    input_username = data.get('username')
    input_email = data.get('email')
    input_password = data.get('password')
    saved_guest_actions = data.get('guestData') # Grabbing temporary browser memory

    if not input_username or not input_email or not input_password:
        return jsonify({"message": "Error: All fields are required!"}), 400
        
    existing_user = User.query.filter((User.username == input_username) | (User.email == input_email)).first()
    if existing_user:
        return jsonify({"message": "Error: User or Email already registered!"}), 400

    # Create the user record and link their temporary guest data to it permanently
    new_user = User(
        username=input_username, 
        email=input_email, 
        password=input_password,
        guest_data=str(saved_guest_actions)
    )
    
    db.session.add(new_user)
    db.session.commit()
    
    return jsonify({"message": f"Success: Account created! Linked guest activity: '{saved_guest_actions}'"}), 201

@app.route("/get-status", methods=["GET"])
def get_status():
    # Simulate checking if a specific prime plot has conflicting holds
    plot_conflict_detected = False 
    
    current_hour = datetime.datetime.now().hour

    if plot_conflict_detected:
        situation = "crisis" # Triggers the Double-Booking Intervention UI
    elif 8 <= current_hour < 12:
        situation = "morning" # Triggers Morning Drone Survey/Site Visit Mode
    else:
        situation = "evening" # Triggers Off-Hours Sapphire Portfolio Analytics Mode

    return jsonify({"situation": situation, "business": "land_portal"})# Home route
@app.route("/")
def home():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)