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
#URL = "http://192.168.1.145:5000/letture"
stato_motore = 0 # tratto da qui la variabile in modo provvisiorio
limite_letture = 5

def irriga():
    print("irrigazione eseguita")
    return "irrigazione"

def illumina():
    print("illuminazione eseguita")
    return "illuminazione"

@app.route("/", methods=["GET","POST"])
def casa():
    messaggio_luci = None
    messaggio_irr = None
    with Session(engine) as session:
        domanda = select(Letture).order_by(desc(Letture.timestamp)).limit(limite_letture)
        ultime_letture= session.execute(domanda).scalars().all()
        #print(ultime_letture)

        if request.method == "POST":
            if "bottone1" in request.form:
                messaggio_irr = irriga()
                stato_motore = 1
            elif "bottone2" in request.form:
                messaggio_luci = illumina()
        else:
            messaggio_luci = None
            messaggio_irr = None
            stato_motore = 0

        return render_template("index3.html",
                               lista_ultime_letture=ultime_letture,
                               messaggio_irr=messaggio_irr,
                               messaggio_luci = messaggio_luci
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