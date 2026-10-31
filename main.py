#ultima modifica: vedi cronologia git.

#problema da risolvere: riuscire a mandare un messaggio confortevole all'utente
#durante la fase di irrigazione avviata all'attivazione del bottone1.
#possibile sol: Utilizzare lo Streaming HTTP (Generators) --> Senza JavaScript !

#libreria per web app
from flask import Flask, render_template, request, jsonify, flash
#libreria per database
from sqlalchemy import create_engine, select, desc
from sqlalchemy.orm import Session
from classi_database import Base, Letture

from motore import Motore
from luci import Luci

import time

#librerie che sono unicamente disponibili su rpi4, non da pc di sviluppo.

#CREO applicazione web:
app = Flask(__name__) #__name__ è una convenzione che dice a Flask dove# si trovano i file nel progetto.
engine = create_engine('sqlite:///Risorse/dati.db', echo = False)
#chiave che mantiene un cookie di salvataggio crittografato e sicuro
app.secret_key = "una-chiave-estremamente-complessa-da-decifrare"

#tratto le variabili di stato in modo provvisiorio (dizionario in vita finché server attivo)
stato_serra = {
    "stato_motore": False,
    "stato_luci": False
}
#imposto un limite di letture da database che si possono vedere dalla web app.
limite_letture = 5
#imposto un limite globale di tempo per l'irrigazione delle piante.
tempo_irrigazione = 15
pompa = Motore(13,5,6)
led = Luci(19)

def irriga(t_irrigazione):
    #logica di simulazione virtuale della pompa peristaltica al lavoro (dopo tolgo 'stato_motore' pk è inutile)
    print("sto irrigando...")
    stato_serra["stato_motore"] = True
    pompa.avanti(100,t_irrigazione)
    pompa.indietro(100,t_irrigazione)
    # Al termine dei n secondi, il motore si spegne
    stato_serra["stato_motore"] = False
    print("irrigazione terminata.")


def illumina():
    #simulazione virtuale dello stato delle luci
    print(f"illuminazione con stato:{stato_serra['stato_luci']}")
    if stato_serra["stato_luci"] == True:
        led.acceso(70)
    else:
        led.spento()

@app.route("/", methods=["GET","POST"])
def casa():
    with Session(engine) as session:
        domanda = select(Letture).order_by(desc(Letture.timestamp)).limit(limite_letture)
        ultime_letture= session.execute(domanda).scalars().all()
        #print(ultime_letture)

        if request.method == "POST":
            if "bottone1" in request.form:
                flash(f"sto irrigando, timer impostato su {tempo_irrigazione} secondi.")
                irriga(tempo_irrigazione)
                flash("irrigazione terminata!")

            elif "bottone2" in request.form:
                #ad ogni click del bottone2 inverto prima lo stato logico delle luci
                stato_serra["stato_luci"] = not stato_serra["stato_luci"]
                # poi chiamo la funzione 'illumina' che userà lo stato aggiornato :)
                illumina()

        return render_template("index.html",
                               lista_ultime_letture=ultime_letture,
                               condizione_luci = stato_serra["stato_luci"]
                               )
@app.route("/letture", methods=["POST"])
def aggiungi_lettura():
        dati_risposta = request.get_json()
        if not dati_risposta or "temp" not in dati_risposta or "hum" not in dati_risposta:
            return {"errore":"servono tutti i campi, mi raccomando :)."}, 400
        with Session(engine) as session:
            nuova_lettura = Letture(dati_risposta["temp"], dati_risposta["hum"])
            print("aggiunta della nuova lettura:")
            print(nuova_lettura.__repr__())
            session.add(nuova_lettura)
            session.commit()

            session.refresh(nuova_lettura)
            return jsonify(nuova_lettura.in_dizionario()), 201

#per ora c'è solo la web app che stampa i dati a schermo
if __name__ == "__main__":
    Base.metadata.create_all(engine)
    app.run(host='0.0.0.0', port=5000, debug=True)
