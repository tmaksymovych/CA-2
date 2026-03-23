from app import create_app
import pika
import random
import time
from app.models import OutboxMessage, db


def setup_queues(channel):
    channel.exchange_declare(exchange='ski_resort', exchange_type='direct')

    channel.queue_declare(queue="errors", durable=True)
    channel.queue_bind(exchange="ski_resort", queue="errors", routing_key="error_key")

    args = {
        "x-dead-letter-exchange": "ski_resort",
        "x-dead-letter-routing-key": "error_key"
    }
    channel.queue_declare(queue="ski_pass_events", durable=True, arguments=args)

def run_relay():
    # 1. Створюємо додаток Flask для доступу до БД
    app = create_app()
    
    # 2. Підключаємось до RabbitMQ
    connection = pika.BlockingConnection(pika.ConnectionParameters(host='rabbitmq'))
    channel = connection.channel()
    setup_queues(channel) # Твоя функція налаштування черг

    print(" [*] Relay started. Checking database for outbox messages...")

    while True:
        with app.app_context():
            # Шукаємо необроблені повідомлення
            messages = OutboxMessage.query.filter_by(processed=False).all()
            
            for msg in messages:
                # Відправляємо в RabbitMQ
                channel.basic_publish(
                    exchange='ski_resort',
                    routing_key='ski_pass_events',
                    body=msg.payload, # Це вже JSON з бази
                    properties=pika.BasicProperties(delivery_mode=2)
                )
                
                # Позначаємо як оброблене
                msg.processed = True
                db.session.commit()
                print(f" [v] Sent message {msg.id} to RabbitMQ")

        time.sleep(5) # Чекаємо 5 секунд перед наступною перевіркою

if __name__ == "__main__":
    run_relay()
