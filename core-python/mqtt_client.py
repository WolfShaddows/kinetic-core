import paho.mqtt.client as mqtt
import json, time

class HysteresisControl:
    is_protected = False

state = HysteresisControl()

def get_smart_pwm(v):
    # Umbrales Industriales
    CUTOFF = 11.8      # No bajar de aquí para proteger electrónica
    START_AGAIN = 13.0 # Solo arrancar cuando haya pulmón de energía
    
    if state.is_protected:
        if v < START_AGAIN: return 0
        state.is_protected = False
        
    if v <= CUTOFF:
        state.is_protected = True
        return 0
    
    # PWM Proporcional: A más voltaje, más hidrógeno generamos
    # Si estamos cerca del tope (13.8V), le damos masa al reactor
    val = (v - 11.5) / (13.8 - 11.5) * 100
    return round(min(max(0, val), 90), 1)

def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload)
        v = float(data.get('v', 0))
        pwm = get_smart_pwm(v)
        
        client.publish("kinetic/control", json.dumps({
            "pwm_hydrolysis": pwm,
            "system_status": "RECOVERY" if state.is_protected else "NOMINAL",
            "timestamp": time.time()
        }))
    except: pass

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_message = on_message
client.connect("localhost", 1883)
client.subscribe("kinetic/sensors")
client.loop_forever()