from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from classi_database import Base, Letture, engine


def seleziona(numero_righe):
    with Session(engine) as session:
        stmt = (
            select(Letture)
            .order_by(Letture.timestamp.desc())
            .limit(numero_righe)
        )
        letture_da_tenere = session.scalars(stmt).all()
        session.expunge_all() #session.expunge_all() così gli oggetti restano usabili anche dopo la chiusura della sessione
        return letture_da_tenere

def eliminazione(letture_da_tenere):
    id_da_tenere = [lettura.id for lettura in letture_da_tenere]
    with Session(engine) as session:
        stmt = delete(Letture)
        if id_da_tenere:
            stmt = stmt.where(Letture.id.notin_(id_da_tenere))
        risultato = session.execute(stmt)
        numero_righe_eliminate = risultato.rowcount
        session.commit()
        print(f"Eliminate {numero_righe_eliminate} letture.")

if __name__ == "__main__":
    eliminazione(seleziona(200))
