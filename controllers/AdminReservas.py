from models.Reservas import Reserva
from database import ConexionDB

class AdminReservas:
    def __init__(self):
        self.db = ConexionDB()

    def guardar(self, reserva):
        sql = "INSERT INTO reservas (id_libro, id_usuario, fecha_reserva, estado) VALUES (?, ?, ?, ?)"
        return self.db.ejecutar_instruccion(sql, (reserva.libro, reserva.usuario, reserva.fecha_reserva, reserva.estado))

    def obtener_todas(self):
        sql = """
            SELECT r.id_reserva, l.titulo, u.nombre || ' ' || u.apellido, r.fecha_reserva, r.estado,
                   r.id_libro, r.id_usuario
            FROM reservas r
            JOIN libros l ON r.id_libro = l.id_libro
            JOIN usuarios u ON r.id_usuario = u.id_usuario
        """
        resultados = self.db.ejecutar_consulta(sql)
        reservas = []
        for d in resultados:
            r = Reserva(libro=d[1], usuario=d[2], fecha_reserva=d[3], estado=d[4], id_reserva=d[0])
            r.id_libro_real = d[5]
            r.id_usuario_real = d[6]
            reservas.append(r)
        return reservas

    def cambiar_estado(self, reserva_obj, nuevo_estado):
        if reserva_obj.id_reserva:
            sql = "UPDATE reservas SET estado = ? WHERE id_reserva = ?"
            return self.db.ejecutar_instruccion(sql, (nuevo_estado, reserva_obj.id_reserva))
        return False

    def eliminar(self, id_reserva):
        sql = "DELETE FROM reservas WHERE id_reserva = ?"
        return self.db.ejecutar_instruccion(sql, (id_reserva,))
        
    def actualizar(self, reserva):
        sql = "UPDATE reservas SET fecha_reserva=?, estado=? WHERE id_reserva=?"
        return self.db.ejecutar_instruccion(sql, (reserva.fecha_reserva, reserva.estado, reserva.id_reserva))

    def verificar_estado_usuario_libro(self, id_libro, id_usuario):
        sql_prestamo = "SELECT id_prestamo FROM prestamos WHERE id_libro = ? AND id_usuario = ? AND estado = 'Pendiente'"
        if self.db.ejecutar_consulta(sql_prestamo, (id_libro, id_usuario)): return "PRESTADO"
        
        sql_reserva = "SELECT id_reserva FROM reservas WHERE id_libro = ? AND id_usuario = ? AND estado = 'Activa'"
        if self.db.ejecutar_consulta(sql_reserva, (id_libro, id_usuario)): return "RESERVADO"
        
        return "OK"