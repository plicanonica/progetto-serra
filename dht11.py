#questa è la funzione che serve unicamente per testare il suddetto sensore
def leggi_dht11(dht):
    temperature = None
    humidity = None

    try:
        temperature = dht.temperature
        humidity = dht.humidity

        if temperature is None or humidity is None:
            print("Errore: lettura nulla. Controlla i collegamenti")

    except RuntimeError as e:
        print(f"Errore di lettura (riprova): {e}")

    #errore generale:
    except Exception as e:
        print(f"attenzione, errore inatteso: {e}")

    return temperature, humidity

