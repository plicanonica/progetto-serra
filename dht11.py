#questa è la funzione di lettura del sensore DHT11 che deve essere implementata dentro a main3.py
def leggi_dht11(dht):
    """Legge temperatura e umidità da un sensore DHT11 già inizializzato. Ritorna (temperature, humidity), None in caso di errore."""
    temperature = None
    humidity = None

    try:
        temperature = dht.temperature
        humidity = dht.humidity

        if temperature is None or humidity is None:
            print("Errore: lettura nulla. Controlla i collegamenti!")

    except RuntimeError as e:
        print(f"Errore di lettura (riprova): {e}")

    #errore generale:
    except Exception as e:
        print(f"attenzione, errore inatteso: {e}")

    return temperature, humidity
