package com.kineticcore;

import org.eclipse.paho.client.mqttv3.*;
import java.io.FileWriter;
import java.io.PrintWriter;
import java.io.File;
import java.io.IOException;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;

public class App {
    private static final String LOG_DIR = "test_results";
    private static final String FILE_PATH = LOG_DIR + "/telemetry_log.csv";
    private static volatile boolean running = true;

    public static void main(String[] args) {
        String broker = "tcp://localhost:1883";
        String clientId = "Kinetic_Auditor_V4_Final";

        File directory = new File(LOG_DIR);
        if (!directory.exists()) directory.mkdir();

        MqttClient client = null;
        try {
            client = new MqttClient(broker, clientId);
            MqttConnectOptions options = new MqttConnectOptions();
            options.setAutomaticReconnect(true);
            options.setCleanSession(true);
            options.setConnectionTimeout(10);
            options.setKeepAliveInterval(20);

            // 1. SHUTDOWN HOOK: Captura CTRL+C y cierra el cliente
            final MqttClient finalClient = client;
            Runtime.getRuntime().addShutdownHook(new Thread(() -> {
                System.out.println("\n[SISTEMA] Cerrando Auditor de forma segura...");
                running = false;
                try {
                    if (finalClient != null && finalClient.isConnected()) {
                        finalClient.disconnect();
                        finalClient.close();
                        System.out.println("[SISTEMA] Cliente MQTT desconectado y recursos liberados.");
                    }
                } catch (MqttException e) {
                    System.err.println("[ERROR] Error al cerrar el cliente: " + e.getMessage());
                }
            }));

            client.connect(options);
            System.out.println("AUDIT_ONLINE: Registro activo y seguro.");

            checkAndCreateHeader();

            // 2. Suscripción con Callback eficiente
            client.subscribe("kinetic/sensors", (topic, message) -> {
                String payload = new String(message.getPayload());
                saveToCSV(payload);
                // Log cada 5 segundos para no saturar la consola
                if (System.currentTimeMillis() % 5000 < 1000) {
                    System.out.println("LOG_SYNC >> Registrando telemetría en disco...");
                }
            });

            // 3. Bucle controlado (No bloqueante infinito)
            while (running) {
                Thread.sleep(500);
            }

        } catch (MqttException | InterruptedException e) {
            System.err.println("FATAL_ERROR: Fallo en el bus de datos.");
            e.printStackTrace();
        } finally {
            // Cierre redundante por seguridad
            try {
                if (client != null && client.isConnected()) {
                    client.disconnect();
                    client.close();
                }
            } catch (MqttException e) {
                // Silencioso al final
            }
        }
    }

    private static void saveToCSV(String data) {
        // Escritura inmediata sin buffer persistente en RAM
        try (PrintWriter pw = new PrintWriter(new FileWriter(FILE_PATH, true))) {
            String ts = LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss"));
            pw.println(ts + "," + data);
            pw.flush(); 
        } catch (IOException e) {
            System.err.println("DISK_IO_ERROR: Fallo de escritura.");
        }
    }

    private static void checkAndCreateHeader() {
        File f = new File(FILE_PATH);
        if (f.length() == 0) {
            try (PrintWriter pw = new PrintWriter(new FileWriter(FILE_PATH, true))) {
                pw.println("Timestamp,Payload_JSON");
            } catch (IOException e) { e.printStackTrace(); }
        }
    }
}