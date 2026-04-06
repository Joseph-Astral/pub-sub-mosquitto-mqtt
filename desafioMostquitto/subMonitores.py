import paho.mqtt.client as mqtt
import time

relatorio = {
    "estufa/temp/ambiente": {"recebidas": 0, "perdidas": 0, "ultimo_id": 0, "qos": 0},
    "estufa/agua/level": {"recebidas": 0, "perdidas": 0, "ultimo_id": 0, "qos": 1},
    "estufa/alerta/incendio": {"recebidas": 0, "perdidas": 0, "ultimo_id": 0, "qos": 2}
}

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("[INFO] Subscriber Conectado! (Aguardando dados...)")
        client.subscribe([
            ("estufa/temp/ambiente", 0),
            ("estufa/agua/level", 1),
            ("estufa/alerta/incendio", 2)
        ])
    else:
        print(f"[ERRO] Falha ao conectar: {reason_code}")

def on_message(client, userdata, message):
    try:
        topic = message.topic
        payload_str = message.payload.decode()
       
        if '|' in payload_str:
            valor, id_chegada = payload_str.split('|')
            id_chegada = int(id_chegada)
        else:
            valor = payload_str
            id_chegada = 0
       
        dados = relatorio[topic]
        dados["recebidas"] += 1
       
        if dados["ultimo_id"] > 0 and id_chegada > 0:
            salto = id_chegada - dados["ultimo_id"]
            if salto > 1:
                dados["perdidas"] += (salto - 1)
       
        dados["ultimo_id"] = id_chegada
        print(f"-> Recebido: [{topic}] Valor: {valor} | ID: {id_chegada}")
    except Exception as e:
        print(f"Erro no processamento: {e}")

client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2, 
    client_id="Monitor_Estufa_99", 
    clean_session=False
)
client.on_connect = on_connect
client.on_message = on_message

client.connect("localhost", 1883, keepalive=60)
client.loop_start()

try:
    while True:
        time.sleep(10)
        print("\n" + "="*50)
        print(f"{'SENSOR':<22} | {'QoS':<3} | {'REC.':<4} | {'PERD.'}")
        print("-" * 50)
        for t, d in relatorio.items():
            nome = t.split('/')[-1].upper()
            print(f"{nome:<22} | {d['qos']:<3} | {d['recebidas']:<4} | {d['perdidas']}")
        print("="*50 + "\n")
except KeyboardInterrupt:
    print("\nEncerrando...")
    client.loop_stop()
    client.disconnect()