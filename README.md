# Phishing Simulation Project

This is a Flask-based phishing simulation application.

## Project Structure

- **backend/**: Contains the Flask application code.
  - `app.py`: Main application file.
  - `routes/`: API routes (currently empty, can be expanded).
  - `models/`: Data models (currently empty).
  - `services/`: Business logic services (currently empty).

- **frontend/**: Frontend assets.
  - `static/`: Static files (CSS, JS, images).
  - `templates/`: Jinja2 templates.

- **datastore/**: Data storage.
  - `phishing_simulation.db`: SQLite database.

- **config/**: Configuration files.
  - `config.py`: Application configuration.

## How to Run

1. Install dependencies: `pip install -r requirements.txt`
2. Navigate to the backend folder: `cd backend`
3. Run the application: `python app.py`

The application will start on http://0.0.0.0:5000

## Responsibilities

- **backend/**: Handles server-side logic, routing, database interactions.
- **frontend/**: Manages UI templates and static assets.
- **datastore/**: Stores persistent data.
- **config/**: Centralizes configuration settings.