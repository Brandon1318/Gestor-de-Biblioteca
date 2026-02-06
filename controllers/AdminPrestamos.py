from datetime import datetime
from models.Prestamo import Prestamo
from database import ConexionDB
from controllers.AdminLibros import AdminLibros

class AdminPrestamos:
    def __init__(self):
        self.db = ConexionDB()
        self.ctrl_libros = AdminLibros()

    def guardar(self, prestamo):
        if self.ctrl_libros.disminuir_cantidad(prestamo.libro):
            sql = """
                INSERT INTO prestamos (id_libro, id_usuario, fecha_prestamo, fecha_limite, fecha_devolucion_real, estado) 
                VALUES (?, ?, ?, ?, ?, ?)
            """
            return self.db.ejecutar_instruccion(sql, (
                prestamo.libro, 
                prestamo.usuario, 
                prestamo.fecha_salida,
                prestamo.fecha_limite, 
                prestamo.fecha_devolucion_real, 
                prestamo.estado
            ))
        return False

    def obtener_todos(self):
        sql = """
            SELECT p.id_prestamo, l.titulo, u.nombre || ' ' || u.apellido, 
                   p.fecha_prestamo, p.fecha_limite, p.fecha_devolucion_real, p.estado,
                   p.id_libro, p.id_usuario
            FROM prestamos p
            JOIN libros l ON p.id_libro = l.id_libro
            JOIN usuarios u ON p.id_usuario = u.id_usuario
        """
        res = self.db.ejecutar_consulta(sql)
        
        lista = []
        for d in res:
            # Mapeamos la columna fecha_prestamo para que la vista no se rompa.
            p = Prestamo(
                libro=d[1], 
                usuario=d[2], 
                fecha_salida=d[3], 
                fecha_limite=d[4], 
                fecha_devolucion_real=d[5], 
                estado=d[6], 
                id_prestamo=d[0]
            )
            p.id_libro_real = d[7]
            p.id_usuario_real = d[8]
            lista.append(p)
        return lista

    def finalizar_prestamo(self, prestamo_obj):
        fecha_hoy = datetime.now().strftime("%d/%m/%Y")
        sql = "UPDATE prestamos SET estado='Devuelto', fecha_devolucion_real=? WHERE id_prestamo=?"
        
        if self.db.ejecutar_instruccion(sql, (fecha_hoy, prestamo_obj.id_prestamo)):
            # Usamos el ID real si está disponible, o el valor que venga
            id_libro_a_reponer = getattr(prestamo_obj, 'id_libro_real', prestamo_obj.libro)
            self.ctrl_libros.aumentar_cantidad(id_libro_a_reponer)
            return True
        return False

    def actualizar(self, prestamo):
        # Solo actualizamos fechas/estado
        sql = "UPDATE prestamos SET fecha_limite=?, fecha_devolucion_real=?, estado=? WHERE id_prestamo=?"
        valores = (prestamo.fecha_limite, prestamo.fecha_devolucion_real, prestamo.estado, prestamo.id_prestamo)
        return self.db.ejecutar_instruccion(sql, valores)

    def eliminar(self, id_prestamo):
        # Obtenemos estado e ID del libro antes de borrar
        sql_check = "SELECT id_libro, estado FROM prestamos WHERE id_prestamo = ?"
        res = self.db.ejecutar_consulta(sql_check, (id_prestamo,))
        
        if res:
            id_libro, estado = res[0]
            sql_del = "DELETE FROM prestamos WHERE id_prestamo = ?"
            if self.db.ejecutar_instruccion(sql_del, (id_prestamo,)):
                if estado == "Pendiente":
                    self.ctrl_libros.aumentar_cantidad(id_libro)
                return True
        return False

    def tiene_prestamo_activo(self, id_libro, id_usuario):
        sql = "SELECT id_prestamo FROM prestamos WHERE id_libro = ? AND id_usuario = ? AND estado = 'Pendiente'"
        return len(self.db.ejecutar_consulta(sql, (id_libro, id_usuario))) > 0