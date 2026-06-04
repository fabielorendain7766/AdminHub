class Config:
    SECRET_KEY = 'FDÑKMGPKMGKNAEOJD,ZKG246T2623QFJ'
    DEBUG      = True

class DevelopmentConfig(Config):
    MYSQL_HOST      = 'localhost'
    MYSQL_USER      = 'root'
    MYSQL_PASSWORD  = 'mysql'
    MYSQL_DB        = 'adminhub'

config = {
    'development': DevelopmentConfig
}
