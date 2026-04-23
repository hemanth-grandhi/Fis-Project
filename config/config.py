import os

# Configuration settings
SECRET_KEY = 'super_secret_key_for_simulation'
DATABASE = os.path.join(os.path.dirname(__file__), '..', 'datastore', 'phishing_simulation.db')

# Flask settings
DEBUG = True
HOST = '0.0.0.0'
PORT = 5000