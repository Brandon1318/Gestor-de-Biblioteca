from models.Recomendaciones import Recomendaciones
from database import ConexionDB

class AdminRecomendaciones:
    def __init__(self):
        self.db = ConexionDB()

    def guardar(self, recomendacion):        
        sql = "INSERT INTO recomendaciones (id_libro, id_usuario, motivo, calificacion) VALUES (?, ?, ?, ?)"
        # recomendacion.libro debe de ser un ID
        val_calif = getattr(recomendacion, 'calificacion', 5)
        return self.db.ejecutar_instruccion(sql, (recomendacion.libro, recomendacion.usuario, recomendacion.motivo, val_calif))

    def obtener_todas(self):
        sql = """
            SELECT r.id_recomendacion, u.nombre || ' ' || u.apellido, l.titulo, r.motivo, r.calificacion
            FROM recomendaciones r
            JOIN libros l ON r.id_libro = l.id_libro
            JOIN usuarios u ON r.id_usuario = u.id_usuario
        """
        res = self.db.ejecutar_consulta(sql)
        lista = []
        for d in res:
            rec = Recomendaciones(id_rec=str(d[0]), usuario=d[1], libro=d[2], motivo=d[3])
            rec.calificacion = d[4]
            lista.append(rec)
        return lista

    def eliminar(self, id_rec):
        sql = "DELETE FROM recomendaciones WHERE id_recomendacion = ?"
        return self.db.ejecutar_instruccion(sql, (id_rec,))
        
    def actualizar(self, recomendacion):
        val_calif = getattr(recomendacion, 'calificacion', 5)
        sql = "UPDATE recomendaciones SET motivo=?, calificacion=? WHERE id_recomendacion=?"
        return self.db.ejecutar_instruccion(sql, (recomendacion.motivo, val_calif, recomendacion.id_rec))