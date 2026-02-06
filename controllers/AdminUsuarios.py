from models.Usuario import Usuario
from database import ConexionDB

class AdminUsuarios:
    def __init__(self):
        self.db = ConexionDB()

    def guardar(self, usuario):
        sql = """
            INSERT INTO usuarios (
                nombre, apellido, direccion, telefono, 
                fecha_nacimiento, fecha_inscripcion, fecha_vigencia, 
                cuota, monto_cuota, meses_vencidos
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        valores = (
            usuario.nombre, usuario.apellido, usuario.direccion, usuario.telefono,
            usuario.fecha_nacimiento, usuario.fecha_inscripcion, usuario.fecha_vigencia,
            usuario.id_cuota, usuario.monto_cuota, usuario.meses_vencidos
        )
        return self.db.ejecutar_instruccion(sql, valores)

    def obtener_todos(self):
        sql = "SELECT * FROM usuarios"
        resultados = self.db.ejecutar_consulta(sql)
        usuarios = []
        for datos in resultados:
            
            usuario = Usuario(
                nombre=datos[1], 
                apellido=datos[2],
                direccion=datos[5], 
                telefono=datos[6],
                fecha_nacimiento=datos[7],
                fecha_inscripcion=datos[8],
                fecha_vigencia=datos[9],
                id_cuota=datos[4],
                monto_cuota=datos[10], 
                meses_vencidos=datos[3],
                id_usuario=datos[0]
            )
            usuarios.append(usuario)
        return usuarios

    def eliminar(self, id_usuario):
        sql = "DELETE FROM usuarios WHERE id_usuario = ?"
        return self.db.ejecutar_instruccion(sql, (id_usuario,))

    def actualizar(self, usuario):
        sql = """
            UPDATE usuarios SET
                nombre=?, apellido=?, direccion=?, telefono=?, 
                fecha_nacimiento=?, fecha_inscripcion=?, fecha_vigencia=?, 
                cuota=?, monto_cuota=?, meses_vencidos=?
            WHERE id_usuario=?
        """
        valores = (
            usuario.nombre, usuario.apellido, usuario.direccion, usuario.telefono,
            usuario.fecha_nacimiento, usuario.fecha_inscripcion, usuario.fecha_vigencia,
            usuario.id_cuota, usuario.monto_cuota, usuario.meses_vencidos,
            usuario.id_usuario
        )
        return self.db.ejecutar_instruccion(sql, valores)