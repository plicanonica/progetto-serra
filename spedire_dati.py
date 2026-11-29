#script che deve girare separatamente per mandare temp e hum sia allo schermo che all'applicazione web Flask.

#from dht11 import leggi_dht11
import time
import requests

import board
import adafruit_dht
from schermo import Oled

# Rimuovo 'from dht11 import leggi_dht11' perché adafruit_dht gestisce già tutto
#creo una variabile URL contenente il percorso della web app a cui vengono spediti i dati di hum e temp.
URL = "http://192.168.1.145:5000/letture"
#definisco timer di lettura dht11, invio dati e rinnovo del display oled.
timer_invio = 7200
# Inizializzo il sensore DHT11 sul pin D26
dht = adafruit_dht.DHT11(board.D26)
#inizializzo lo schermo: faccio un'istanza alla classe Oled (dunque creo un oggetto 'schermo')
schermo = Oled()

print(f"Script avviato. Invio dati ogni {timer_invio} secondi allo schermo e alla flask app")

try:
    while True:
        try:
            # provo a leggere i dati dal sensore
            temp = dht.temperature
            hum = dht.humidity

        except RuntimeError as errore1:
            # gestisco i 'Checksum error' del DHT11
            # Catturo l'errore
            print(f"Errore di lettura: {errore1}")
            time.sleep(2)
            continue

        if temp is not None and hum is not None:
            # Creo il dizionario (utile per formato.json) con chiavi 'temp' e 'hum'.
            dati = {
                "temp": temp,
                "hum": hum
            }

            # invio dati a display:
            schermo.pulisci()  # pulisco lo schermo in attesa dei prossimi pacchetti di dati da stampare.
            # mostro i dati su schermo:
            schermo.mostra(dati["temp"], dati["hum"])

            try:
                # Invio i dati al server:
                risposta = requests.post(URL, json=dati, timeout=5)
                print(f"Inviato: Temp={temp}°C, Hum={hum}% - Risposta server: {risposta.status_code}")

            except requests.RequestException as errore2:
                print(f"riprovo a mandare un nuovo pacchetto di dati. Errore: {e}")
                time.sleep(2)
                continue
        else:
            print("Lettura vuota (None). riprovo")
            time.sleep(2)
            continue


        # Attendo 'timer_invio' secondi prima della prossima iteraziione
        time.sleep(timer_invio)

except KeyboardInterrupt:
    print("\nProgramma interrotto dall'utente.")
finally:
    # Rilascio il pin del sensore correttamente alla chiusura del proramma
    schermo.pulisci()
    dht.exit()