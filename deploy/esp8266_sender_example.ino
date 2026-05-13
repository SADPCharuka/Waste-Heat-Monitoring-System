#include <ESP8266WiFi.h>
#include <ESP8266HTTPClient.h>
#include <WiFiClient.h>

const char* ssid = "YOUR_WIFI_NAME";
const char* password = "YOUR_WIFI_PASSWORD";
const char* apiUrl = "http://YOUR_PI_IP:8000/api/ingest";

void setup() {
  Serial.begin(115200);
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("WiFi connected");
}

void loop() {
  if (WiFi.status() == WL_CONNECTED) {
    WiFiClient client;
    HTTPClient http;

    http.begin(client, apiUrl);
    http.addHeader("Content-Type", "application/json");

    float voltage = 0.85;
    float currentMa = 72.1;
    float powerMw = voltage * currentMa;

    String body = "{";
    body += "\"source\":\"esp8266\",";
    body += "\"device_name\":\"esp8266-node-1\",";
    body += "\"bus_voltage\":" + String(voltage, 2) + ",";
    body += "\"current_ma\":" + String(currentMa, 2) + ",";
    body += "\"power_mw\":" + String(powerMw, 2);
    body += "}";

    int httpCode = http.POST(body);
    String response = http.getString();
    Serial.println(httpCode);
    Serial.println(response);
    http.end();
  }
  delay(3000);
}
