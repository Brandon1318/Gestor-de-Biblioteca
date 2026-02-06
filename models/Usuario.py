from dataclasses import dataclass

@dataclass
class Usuario:
    nombre: str
    apellido: str
    direccion: str
    telefono: str
    fecha_nacimiento: str
    fecha_inscripcion: str
    fecha_vigencia: str
    id_cuota: str
    monto_cuota: str     
    meses_vencidos: int
    id_usuario: int = None

    def to_csv(self):
        return f"{self.nombre},{self.apellido},{self.direccion},{self.telefono},{self.fecha_nacimiento},{self.fecha_inscripcion},{self.fecha_vigencia},{self.id_cuota},{self.monto_cuota},{self.meses_vencidos}"