import paho.mqtt.client as mqtt
import time, json, random

BROKER = "localhost"
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

# Estado de planta inicial
water_reserve = 5.0
cap_charge = 13.5
temp_h2o = 25.0
current_pwm = 0.0
total_km = 0.0

def on_control(client, userdata, msg):
    global current_pwm
    try:
        data = json.loads(msg.payload)
        current_pwm = float(data.get("pwm_hydrolysis", 0.0))
    except: pass

client.on_message = on_control
client.connect(BROKER, 1883)
client.subscribe("kinetic/control")
client.loop_start()

print("HARDWARE_CORE: Iniciando Test 4 con Equilibrio Dinámico...")

try:
    while True:
        rpm = random.randint(2800, 3400)
        
        # 1. Movimiento
        avance = (rpm / 3000) * 0.0277
        total_km += avance
        
        # 2. Equilibrio Energético (Ecuación Ajustada)
        recuperacion = (rpm - 2750) * 0.00025  # Más eficiente
        consumo_elec = current_pwm * 0.00050   # Gasto real de la celda
        cap_charge += (recuperacion - consumo_elec)
        
        # Limitar voltaje físico de los capacitores
        cap_charge = min(max(9.0, cap_charge), 14.2)
        
        # 3. Equilibrio de Masa (Recuperación del 99.1%)
        # El agua se gasta solo cuando hay hidrólisis activa
        loss = (current_pwm * 0.00015) 
        recovery = loss * 0.991 
        water_reserve -= (loss - recovery)
        
        # 4. Telemetría
        payload = {
            "rpm": rpm, "v": round(cap_charge, 3),
            "water": round(water_reserve, 6),
            "temp": round(temp_h2o, 2),
            "pwm_active": round(current_pwm, 1),
            "km": round(total_km, 4)
        }
        client.publish("kinetic/sensors", json.dumps(payload))
        
        if int(total_km) % 5 == 0:
            print(f"CHECKPOINT >> {total_km:.0f} KM | Bus: {cap_charge:.2f}V | H2O: {water_reserve:.4f}L")
        
        time.sleep(1)
except KeyboardInterrupt:
    client.disconnect()