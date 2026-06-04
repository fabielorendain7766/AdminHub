import os

class Config:
    SECRET_KEY = 'FDÑKMGPKMGKNAEOJD,ZKG246T2623QFJ'
    DEBUG      = True

class DevelopmentConfig(Config):
    """
    MYSQL_HOST      = 'localhost'
    MYSQL_USER      = 'root'
    MYSQL_PASSWORD  = 'mysql'
    MYSQL_DB        = 'adminhub'
    """
    MYSQL_HOST = os.environ.get('MYSQL_HOST')
    MYSQL_USER = os.environ.get('MYSQL_USER')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD')
    MYSQL_DB = os.environ.get('MYSQL_DATABASE')
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT', 3306))

config = {
    'development': DevelopmentConfig
}
