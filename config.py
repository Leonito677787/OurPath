class Config:
    SECRET_KEY = 'awdsawdsawdsawdsawdsawds'
    DEBUG = True


class DevelopmentConfig(Config):
    MYSQL_HOST = 'localhost'
    MYSQL_USER = 'root'
    MYSQL_PASSWORD = 'mysql'
    MYSQL_DB = 'ourpath'
    MYSQL_PORT = 3306

    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = 'tucorreo@gmail.com'
    MAIL_PASSWORD = 'abcdefghijklmnop'
    MAIL_DEFAULT_SENDER = ('OurPath', 'tucorreo@gmail.com')


config = {
    'development': DevelopmentConfig
}
