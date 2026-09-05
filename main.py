#ultima modifica: 29/08/26 --in serata.

#libreria per web app
from flask import Flask, render_template, request, jsonify
#libreria per database
from sqlalchemy import create_engine, select, desc
from sqlalchemy.orm import Session
from classi_database import Base, Letture

import time
import requests

#librerie sono unicamente disponibili su rpi4, non da pc di sviluppo.

#import adafruit_dht
#import board
#from dht11 import leggi_dht11
#from schermo import *

#CREO applicazione web:
app = Flask(__name__) #__name__ è una convenzione che dice a Flask dove# si trovano i file nel progetto.
engine = create_engine('sqlite:///Risorse/dati.db', echo = False)

#tratto le variabili di stato in modo provvisiorio (dizionario in vita finché server attivo)
stato_serra = {
    "stato_motore": False,
    "stato_luci": False
}
limite_letture = 5

def irriga(secondi=5):
    print("sto irrigando...")
    stato_serra["stato_motore"] = True
    time.sleep(secondi)
    # Al termine dei 5 secondi, il motore si spegne
    stato_serra["stato_motore"] = False
    return "irrigazione terminata!"


def illumina():
    print(f"illuminazione con stato:{stato_serra['stato_luci']}")
    return True

@app.route("/", methods=["GET","POST"])
def casa():
    with Session(engine) as session:
        domanda = select(Letture).order_by(desc(Letture.timestamp)).limit(limite_letture)
        ultime_letture= session.execute(domanda).scalars().all()
        #print(ultime_letture)

        if request.method == "POST":
            if "bottone1" in request.form:
                irriga()

            elif "bottone2" in request.form:
                # prima inverto lo stato ad ogni click del pulsante1
                stato_serra["stato_luci"] = not stato_serra["stato_luci"]
                # poi chiamo la funzione 'illumina' che userà lo stato aggiornato
                illumina()

        return render_template("index.html",
                               lista_ultime_letture=ultime_letture,
                               messaggio_irr=stato_serra["stato_motore"],
                               messaggio_luci = stato_serra["stato_luci"]
                               )
@app.route("/letture", methods=["POST"])
def aggiungi_lettura():
        dati_risposta = request.get_json()
        if not dati_risposta or "temp" not in dati_risposta or "hum" not in dati_risposta:
            return {"errore":"servono tutti i campi, mi raccomando :)."}, 400
        with Session(engine) as session:
            nuova_lettura = Letture(dati_risposta["temp"], dati_risposta["hum"], stato_motore)
            print("aggiunta della nuova lettura:")
            print(nuova_lettura.__repr__())
            session.add(nuova_lettura)
            session.commit()

            session.refresh(nuova_lettura)
            return jsonify(nuova_lettura.in_dizionario()), 201

#per ora c'è solo la web app che stampa i dati a schermo
if __name__ == "__main__":
    Base.metadata.create_all(engine)
    app.run(host='0.0.0.0', port=5000, debug=False)