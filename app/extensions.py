from flask_pymongo import PyMongo
import os

mongo = PyMongo()

def init_extensions(app):
    mongodb_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/github_webhooks')
    app.config['MONGO_URI'] = mongodb_uri
    mongo.init_app(app)
