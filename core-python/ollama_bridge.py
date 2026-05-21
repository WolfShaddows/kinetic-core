import requests
import json

class OllamaController:
    def __init__(self, model="deepseek-r1:8b"):
        self.url = "http://localhost:11434/api/generate"
        self.model = model

    def analyze_telemetry(self, sensor_data):
        prompt = f"""
        Analiza estos datos de telemetría de Kinetic-Core:
        RPM: {sensor_data['rpm']}
        Voltaje: {sensor_data['v']}
        Amperaje: {sensor_data['a']}
        
        ¿Es eficiente activar la carga del generador ahora? Responde solo 'ACTIVATE' o 'STANDBY' 
        basado en la optimización de inercia.
        """
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }
        
        response = requests.post(self.url, json=payload)
        return response.json().get("response")

# Instancia para uso global
ai_controller = OllamaController()