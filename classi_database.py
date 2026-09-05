from datetime import datetime

from sqlalchemy import create_engine, Integer,Float, DateTime, String
from sqlalchemy.orm import Session, DeclarativeBase,Mapped, MappedColumn

#creo connessione al database
engine = create_engine('sqlite:///Risorse/dati.db', echo=True) #echo = True: stampo a schermo tutte le query generate da sqlalchemy

class Base(DeclarativeBase):
    pass

class Letture(Base):
    #configurazione delle colonne della tabella = attributi della classe Misure
    __tablename__ = 'misurazioni'
    id: Mapped[int] = MappedColumn(Integer, primary_key=True)
    temperatura: Mapped[float] = MappedColumn(Float)
    umidita: Mapped[int] = MappedColumn(Integer)
    #statoMotore: Mapped[int] = MappedColumn(Integer)
    timestamp: Mapped[datetime] = MappedColumn(DateTime, default= datetime.now)

    def __init__(self, temperatura: float, umidita: int): #ev anche: statoMotore: int
        self.temperatura = temperatura
        self.umidita = umidita
        #self.statoMotore = statoMotore

    def __repr__(self):
        return f"<Misure: N:{self.id}, temp:{self.temperatura}, umidita:{self.umidita}, ts:{self.timestamp}>" #ev anche: motore:{self.statoMotore}

#metodo che restituisce se necessario i dati sotto dizionario, utile per formati json.
    def in_dizionario(self):
        return {
            "id":self.id,
            "temperatura":self.temperatura,
            "umidita":self.umidita,
            #"motore": self.statoMotore,
            "timestamp":self.timestamp
        }

if __name__ == '__main__':
    #creo la tabella se non esiste già.
    Base.metadata.create_all(engine)

"""""
test di aggiunta d'istanza alla tabella: 

     with Session(engine) as session:
        nuova_lettura = Letture(12, 5, 0)
        session.add(nuova_lettura)
        session.commit()
        
"""""