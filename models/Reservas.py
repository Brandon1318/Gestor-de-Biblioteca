from dataclasses import dataclass

@dataclass
class Reserva:
    libro: str
    usuario: str
    fecha_reserva: str
    estado: str = "Activa" 
    id_reserva: int = None
    id_libro_real: int = None
    id_usuario_real: int = None

    def to_csv(self):
        return f"{self.libro},{self.usuario},{self.fecha_reserva},{self.estado}"