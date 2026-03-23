import os

class Config:
    # Налаштування RabbitMQ
    RABBIT_MQ_HOST = os.environ.get('RABBIT_MQ_HOST', 'localhost')
    RABBITMQ_USER = os.environ.get('RABBITMQ_USER', 'guest')
    RABBITMQ_PASS = os.environ.get('RABBITMQ_PASS', 'guest')
    
    # Назви черг та обмінників
    QUEUE_NAME = os.environ.get('QUEUE_NAME', 'ski_pass_events')
    EXCHANGE_NAME = os.environ.get('EXCHANGE_NAME', 'ski_resort')
    