from dataclasses import dataclass

@dataclass
class Libro:
    codigo: str
    titulo: str
    isbn: str      
    edicion: str   
    editorial: str
    anio_impresion: str  
    num_copias: int      
    autores: str = ""   
    id_libro: int = None

    def to_csv(self):
        return f"{self.codigo},{self.titulo},{self.autores},{self.isbn},{self.edicion},{self.editorial},{self.anio_impresion},{self.num_copias}"