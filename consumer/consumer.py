import pika
import time
import random
from config import Config


def callback(ch, method, properites, body):
    print(" [x] Recieved %r" % body)

    if random.randint(1, 5) > 3:
        print(" [!] ERROR: message sent to DLQ")
        ch.basic_reject(delivery_tag=method.delivery_tag, requeue=False)
    else:
        print(" [v] SUCCESS")
        ch.basic_ack(delivery_tag=method.delivery_tag)

def recieve_message():
    print("Receiving messages from " + Config.RABBIT_MQ_HOST)

    connection = pika.BlockingConnection(pika.ConnectionParameters(
        host=Config.RABBIT_MQ_HOST,
        credentials=pika.PlainCredentials(Config.RABBITMQ_USER, Config.RABBITMQ_PASS)
    ))
    channel = connection.channel()
    
    args = {
        "x-dead-letter-exchange": Config.EXCHANGE_NAME,
        "x-dead-letter-routing-key": "error_key"
    }
    channel.queue_declare(queue=Config.QUEUE_NAME, durable=True, arguments=args)
    channel.basic_consume(queue=Config.QUEUE_NAME, on_message_callback=callback)

    print(' [*] Waiting for messages. To exit press CTRL+C')
    channel.start_consuming()

if __name__ == "__main__":
    recieve_message()