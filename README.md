
# Blood & Organ Donation Portal

A Flask-based web application for managing blood and organ donations.

## Features
- User registration and authentication (Donors, Recipients, Hospitals)
- Blood and organ donation management
- Search and filter donations
- Contact system between recipients and donors
- Responsive Bootstrap UI

## Tech Stack
- **Backend:** Python Flask
- **Database:** SQLAlchemy with SQLite
- **Frontend:** Bootstrap 5, Font Awesome
- **Authentication:** Flask-Login
- **Forms:** Flask-WTF, WTForms

## Installation

### Prerequisites
- Python 3.11+
- pip

### Setup
1. Clone the repository:
```bash
git clone https://github.com/shaikmohammadrafi77/blooddonation-.git
cd blooddonation-
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python main.py
```

4. Open your browser and navigate to `http://localhost:5000`

## Usage
1. Register as a Donor, Recipient, or Hospital
2. Donors can register blood/organ donations
3. Recipients and Hospitals can search and contact donors
4. Use the dashboard to manage your donations or searches

## Database
The application uses SQLite database (`donation_portal.db`) which is created automatically when you first run the app.

## Contributing
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License
This project is open source and available under the MIT License.
