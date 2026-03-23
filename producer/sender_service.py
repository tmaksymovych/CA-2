import pika
import json
import time
import random

def setup_queues(channel):
    channel.exchange_declare(exchange='ski_resort', exchange_type='direct')

    channel.queue_declare(queue="errors", durable=True)
    channel.queue_bind(exchange="ski_resort", queue="errors", routing_key="error")

    args = {
        "x-dead-letter-queue": "errors",
        "x-dead-letter-routing-key": "error"
    }
    channel.queue_declare(queue="ski_pass_events", durable=True, arguments=args)

def callback(ack, method, properties, body):
    print(f" [x] Received {body.decode()}")

    if random.randint(1, 5) > 3:
        print(" [x] Simulating processing failure")
        
        ack.basic_reject(delivery_tag=method.delivery_tag, requeue=False)
    else:
        print(" [x] Processing successful")
        ack.basic_ack(delivery_tag=method.delivery_tag)


