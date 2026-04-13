import os
from dotenv import load_dotenv

load_dotenv()


SECRET_KEY = os.environ.get('SECRET_KEY')
DOCS_URL = os.environ.get('DOCS_URL')

MONGO_HOST = os.environ.get('MONGO_HOST')
MONGO_PORT = os.environ.get('MONGO_PORT')
MONGO_USERNAME = os.environ.get('MONGO_USERNAME')
MONGO_PASSWORD = os.environ.get('MONGO_PASSWORD')
MONGO_CLUSTER = os.environ.get('MONGO_CLUSTER')
MONGO_CLUSTER_DB = os.environ.get('MONGO_CLUSTER_DB')


# Database name
DATABASE_NAME = 'Golbal_Authentication'

MONGODB_CONNECTION = None

if MONGO_HOST and MONGO_PORT:
    MONGODB_CONNECTION = f'{MONGO_HOST}:{MONGO_PORT}'

if MONGO_USERNAME and MONGO_PASSWORD:
    MONGODB_CONNECTION = (
        f'mongodb+srv://{MONGO_USERNAME}:{MONGO_PASSWORD}'
        f'@{MONGO_CLUSTER}/{MONGO_CLUSTER_DB}'
    )
