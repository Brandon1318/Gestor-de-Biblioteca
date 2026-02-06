from dataclasses import dataclass

@dataclass
class Recomendaciones:
    id_rec: any 
    usuario: str
    libro: str
    motivo: str
    calificacion: int = 5

    def to_csv(self):
        return f"{self.id_rec},{self.usuario},{self.libro},{self.motivo},{self.calificacion}"