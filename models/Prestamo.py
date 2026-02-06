from dataclasses import dataclass

@dataclass
class Prestamo:
    libro: str
    usuario: str
    fecha_salida: str
    fecha_limite: str          
    fecha_devolucion_real: str = "---" 
    estado: str = "Pendiente"
    id_prestamo: int = None
    id_libro_real: int = None
    id_usuario_real: int = None

    def to_csv(self):
        return f"{self.libro},{self.usuario},{self.fecha_salida},{self.fecha_limite},{self.fecha_devolucion_real},{self.estado}"