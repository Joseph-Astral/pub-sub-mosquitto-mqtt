import paho.mqtt.client as mqtt
import time
import random

BROKER = "localhost"  # ou "127.0.0.1"
PORT = 1883

seq_temp = 0
seq_agua = 0
seq_fogo = 0

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("[INFO] Publisher conectado e pronto!")
    else:
        print(f"[ERRO] Falha ao conectar. Código: {reason_code}")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, "Estufa_Publisher_Hardware")
client.on_connect = on_connect
client.reconnect_delay_set(min_delay=1, max_delay=60)

client.connect(BROKER, PORT, keepalive=60)
client.loop_start()

print("--- PUBLISHER: Simulador de Sensores Ativo ---")

try:
    count = 0
    while True:
        count += 1
        if client.is_connected():
            if count % 5 == 0:
                seq_temp += 1
                val = round(random.uniform(20, 30), 1)
                client.publish("estufa/temp/ambiente", f"{val}|{seq_temp}", qos=0)
                print(f"[QoS 0] Enviado: {val}°C (ID:{seq_temp})")

            if count % 30 == 0:
                seq_agua += 1
                val = random.randint(10, 100)
                client.publish("estufa/agua/level", f"{val}|{seq_agua}", qos=1)
                print(f"[QoS 1] Enviado: Nível {val}% (ID:{seq_agua})")

            if random.random() < 0.03:
                seq_fogo += 1
                client.publish("estufa/alerta/incendio", f"FOGO!|{seq_fogo}", qos=2)
                print(f"[QoS 2] !!! ALERTA ENVIADO (ID:{seq_fogo}) !!!")
        else:
            print("[AVISO] Offline. Tentando reconectar...")
       
        time.sleep(1)
except KeyboardInterrupt:
    print("\nEncerrando Publisher...")
    client.disconnect()