import numpy as np

def calculate_efficiency(rpm, torque_nm, energy_extracted_watts):
    # Potencia mecánica del eje (P = torque * velocidad_angular)
    angular_velocity = (2 * np.pi * rpm) / 60
    mechanical_power = torque_nm * angular_velocity
    
    # Eficiencia teórica considerando Ley de Lenz y fricción
    # Suponemos un factor de arrastre magnético k
    k = 0.15 
    drag_loss = k * (energy_extracted_watts ** 1.1)
    
    net_gain = energy_extracted_watts - drag_loss
    
    return {
        "mechanical_power_w": mechanical_power,
        "net_gain_w": net_gain,
        "efficiency_ratio": net_gain / mechanical_power if mechanical_power > 0 else 0
    }

# Datos iniciales para testear con Qwen2-Math
test_rpm = 3000
test_torque = 50 # Nm
extracted = 500 # Watts

res = calculate_efficiency(test_rpm, test_torque, extracted)
print(f"Ganancia Neta: {res['net_gain_w']:.2f} W")