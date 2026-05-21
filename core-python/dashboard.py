import streamlit as st
import paho.mqtt.client as mqtt
import json
import pandas as pd
import time
from datetime import datetime
from queue import Queue

st.set_page_config(page_title="Kinetic-Core: Zero-Lithium Dashboard", layout="wide")
st.title("INDUSTRY_MONITOR: Kinetic-Core Dual Propulsion")

@st.cache_resource
def get_data_queue():
    return Queue()

data_queue = get_data_queue()

if 'history' not in st.session_state:
    st.session_state.history = []

@st.cache_resource
def start_mqtt():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    def on_message(client, userdata, msg):
        try:
            payload = json.loads(msg.payload)
            if msg.topic == "kinetic/sensors":
                data_queue.put(payload)
        except: pass
    client.on_message = on_message
    client.connect("localhost", 1883)
    client.subscribe("kinetic/sensors")
    client.loop_start()
    return client

mqtt_client = start_mqtt()

# Procesamiento de buffer
while not data_queue.empty():
    raw_data = data_queue.get()
    entry = {
        'time': datetime.now().strftime('%H:%M:%S'),
        'v': float(raw_data.get('v', 0.0)),
        'water': float(raw_data.get('water', 5.0)),
        'temp': float(raw_data.get('temp', 25.0)),
        'pwm_active': float(raw_data.get('pwm_active', 0.0)),
        'km': float(raw_data.get('km', 0.0))
    }
    st.session_state.history.append(entry)
    if len(st.session_state.history) > 50:
        st.session_state.history.pop(0)

df = pd.DataFrame(st.session_state.history)

if not df.empty:
    last = df.iloc[-1]
    
    # 1. MÉTRICAS DE RENDIMIENTO (Odómetro)
    m_km, m_v, m_w, m_t = st.columns(4)
    m_km.metric("TOTAL_DISTANCE", f"{last['km']:.2f} KM", delta="ACTIVE")
    m_v.metric("BUS_VOLTAGE", f"{last['v']:.2f} V")
    m_w.metric("H2O_RESERVE", f"{last['water']:.4f} L")
    m_t.metric("CORE_TEMP", f"{last['temp']:.1f} °C")

    # 2. CÁLCULO DE AUTONOMÍA PROYECTADA
    agua_gastada = 5.0 - last['water']
    if agua_gastada > 0.0001:
        autonomia_est = (last['km'] / agua_gastada) * 5.0
    else:
        autonomia_est = 3400.0

    st.divider()
    c1, c2, c3 = st.columns(3)
    c1.subheader("📈 Kilómetros Recorridos")
    st.line_chart(df.set_index('time')['km'])
    
    with c2:
        st.subheader("🤖 IA Status")
        st.write(f"PROYECTED_RANGE: **{autonomia_est:.0f} KM**")
        st.write(f"PWM_LOAD: **{last['pwm_active']}%**")
        st.progress(min(last['pwm_active']/100, 1.0))

    with c3:
        st.subheader("🛡️ Industry Safety")
        if last['v'] < 12.1:
            st.error("LOW_VOLTAGE: RECOVERY_MODE")
        elif last['temp'] > 45:
            st.warning("THERMAL_STRESS: COOLING_ACTIVE")
        else:
            st.success("SYSTEM_NOMINAL")

    st.table(df.tail(5))
else:
    st.warning("SYSTEM_IDLE: Waiting for telemetry on kinetic/sensors...")

time.sleep(0.5)
st.rerun()