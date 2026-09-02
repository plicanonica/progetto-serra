#script che deve girare separatamente per mandare temp e hum.

#from dht11 import leggi_dht11
import time
import requests
import board
import adafruit_dht

# Rimuovo 'from dht11 import leggi_dht11' perché adafruit_dht gestisce già tutto

URL = "http://192.168.1.145:5000/letture"

# Inizializzo il sensore DHT11 sul pin D26
dht = adafruit_dht.DHT11(board.D26)

print("Script avviato. Invio dati ogni 10 secondi...")

try:
    while True:
        try:
            # Tento di leggere i dati dal sensore
            temp = dht.temperature
            hum = dht.humidity

            # Controllo che i dati non siano None e siano validi
            if temp is not None and hum is not None:
                # Creo il dizionario con le chiavi come stringhe "temperatura" e "umidita"
                dati = {
                    "temp": temp,
                    "hum": hum
                }

                # Invio i dati al server
                risposta = requests.post(URL, json=dati, timeout=5)
                print(f"Inviato: Temp={temp}°C, Hum={hum}% - Risposta server: {risposta.status_code}")
            else:
                print("Lettura vuota (None)")

        except RuntimeError as error:
            # gestisco i 'Checksum error'
            # Catturo l'errore
            print(f"Errore di lettura (riprova): {error.args[0]}")

        # Attendo 10 secondi prima della prossima lettura
        time.sleep(10)

except KeyboardInterrupt:
    print("\nProgramma interrotto dall'utente.")
finally:
    # Rilascio il pin del sensore correttamente alla chiusura
    dht.exit()
