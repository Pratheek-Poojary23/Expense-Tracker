
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import Config

db = SQLAlchemy()

#
# 
# 
# def create_app(test_config=None):
    app = Flask(__name__)

    app.config.from_object(Config)

    db.init_app(app)

    from app.routes import main
    app.register_blueprint(main)

    with app.app_context():
        from app.models import Expense
        db.create_all()

    return app
