from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config # import the Config class from the config.py file

app = Flask(__name__)
app.config.from_object(Config) # Configuration from config.py
db = SQLAlchemy(app) # DB object connected to app

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'index'

@login_manager.user_loader
def load_user(user_id: str):
    from app.models import User
    return db.session.get(User, int(user_id))

from app import routes, models
from app import routes