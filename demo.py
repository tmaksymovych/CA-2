import requests
import time
import random

BASE_URL = "http://localhost:5000"

def run_demo():
    print("🚀 Запуск демонстрації Лабораторної №2...")
    
    names = ["Тимур", "Олексій", "Марія", "Ірина", "Максим"]
    
    for i, name in enumerate(names):
        email = f"user_{random.randint(1000, 9999)}@example.com"
        payload = {
            "name": name,
            "email": email
        }
        
        print(f"\n[Шаг {i+1}] Створення відвідувача: {name} ({email})")
        
        try:
            # 1. Відправляємо запит до API (Producer)
            response = requests.post(f"{BASE_URL}/visitors", json=payload)
            
            if response.status_code == 201:
                visitor_id = response.json().get("id")
                print(f" ✅ API: Відвідувача створено (ID: {visitor_id}). Запис в Outbox додано.")
                
                # 2. Одразу купуємо скі-пас для цього юзера
                pass_payload = {
                    "type": "day_pass",
                    "valid_from": "2026-03-23T09:00:00",
                    "valid_to": "2026-03-23T18:00:00"
                }
                pass_res = requests.post(f"{BASE_URL}/visitors/{visitor_id}/ski-passes", json=pass_payload)
                if pass_res.status_code == 201:
                    print(f" ✅ API: Скі-пас придбано. Подію 'ski_pass_bought' додано в Outbox.")
            else:
                print(f" ❌ API Помилка: {response.text}")
                
        except Exception as e:
            print(f" ❌ Не вдалося з'єднатися з API: {e}")
        
        # Робимо невеличку паузу між запитами
        time.sleep(1)

    print("\n" + "="*50)
    print("🏁 Демонстрація завершена!")
    print("Тепер перевір:")
    print("1. Логи 'resort_relay' — побачиш відправку повідомлень.")
    print("2. Логи 'resort_consumer' — побачиш обробку або помилки (Random).")
    print("3. Панель RabbitMQ (localhost:15672) — чергу 'errors'.")
    print("="*50)

if __name__ == "__main__":
    run_demo()