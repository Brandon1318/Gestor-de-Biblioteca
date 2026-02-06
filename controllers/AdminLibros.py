from models.Libro import Libro
from database import ConexionDB

class AdminLibros:
    def __init__(self):
        self.db = ConexionDB()

    def _procesar_autores(self, id_libro, string_autores):
        """Maneja la lógica de la relación N:M entre Libros y Autores."""
        if not string_autores: return
        
        #limpiamos relaciones anteriores para evitar duplicados al editar
        self.db.ejecutar_instruccion("DELETE FROM autor_libro WHERE id_libro = ?", (id_libro,))
        
        lista_autores = string_autores.split(',')
        for autor_completo in lista_autores:
            autor_completo = autor_completo.strip()
            if not autor_completo: continue
            
            #separamos los nombres del apellido
            partes = autor_completo.split(' ', 1)
            nombre = partes[0]
            apellido = partes[1] if len(partes) > 1 else " "
            
            #verificamos si el autor existe
            sql_buscar = "SELECT id_autor FROM autores WHERE nombre=? AND apellido=?"
            res = self.db.ejecutar_consulta(sql_buscar, (nombre, apellido))
            
            if res:
                id_autor = res[0][0]
            else:
                #si este no existe, lo creamos
                sql_insert_autor = "INSERT INTO autores (nombre, apellido) VALUES (?, ?)"
                id_autor = self.db.ejecutar_instruccion(sql_insert_autor, (nombre, apellido))
            
            #creamos la relación para la tabla intermedia
            if id_autor:
                self.db.ejecutar_instruccion("INSERT INTO autor_libro (id_autor, id_libro) VALUES (?, ?)", (id_autor, id_libro))

    def guardar(self, libro):
        sql = """
            INSERT INTO libros (
                codigo, titulo, isbn, edicion, editorial, anio_impresion, num_copias
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        valores = (libro.codigo, libro.titulo, libro.isbn, libro.edicion, libro.editorial, libro.anio_impresion, libro.num_copias)
        
        id_libro_nuevo = self.db.ejecutar_instruccion(sql, valores)
        
        if id_libro_nuevo:
            self._procesar_autores(id_libro_nuevo, libro.autores)
            return True
        return False

    def obtener_todos(self):
        sql = """
            SELECT l.id_libro, l.codigo, l.titulo, l.isbn, l.edicion, l.editorial, l.anio_impresion, l.num_copias,
                   GROUP_CONCAT(a.nombre || ' ' || a.apellido, ', ') as lista_autores
            FROM libros l
            LEFT JOIN autor_libro al ON l.id_libro = al.id_libro
            LEFT JOIN autores a ON al.id_autor = a.id_autor
            GROUP BY l.id_libro
        """
        resultados = self.db.ejecutar_consulta(sql)
        libros = []
        for d in resultados:
            autores_str = d[8] if d[8] else ""
            libro = Libro(
                codigo=d[1], titulo=d[2], isbn=d[3], edicion=d[4], editorial=d[5], 
                anio_impresion=d[6], num_copias=d[7], autores=autores_str, id_libro=d[0]
            )
            libros.append(libro)
        return libros

    def actualizar(self, libro):
        sql = """
            UPDATE libros SET
                codigo=?, titulo=?, isbn=?, edicion=?, editorial=?, anio_impresion=?, num_copias=?
            WHERE id_libro=?
        """
        valores = (libro.codigo, libro.titulo, libro.isbn, libro.edicion, libro.editorial, libro.anio_impresion, libro.num_copias, libro.id_libro)
        
        if self.db.ejecutar_instruccion(sql, valores):
            self._procesar_autores(libro.id_libro, libro.autores)
            return True
        return False

    def eliminar(self, id_libro):
        #borrado manual de relaciones para asegurar integridad
        self.db.ejecutar_instruccion("DELETE FROM autor_libro WHERE id_libro = ?", (id_libro,))
        return self.db.ejecutar_instruccion("DELETE FROM libros WHERE id_libro = ?", (id_libro,))
    
    def disminuir_cantidad(self, id_libro):
        sql_check = "SELECT num_copias FROM libros WHERE id_libro = ?"
        resultado = self.db.ejecutar_consulta(sql_check, (id_libro,))
        
        if resultado and resultado[0][0] > 0:
            sql_update = "UPDATE libros SET num_copias = num_copias - 1 WHERE id_libro = ?"
            return self.db.ejecutar_instruccion(sql_update, (id_libro,))
        return False

    def aumentar_cantidad(self, id_libro):
        sql = "UPDATE libros SET num_copias = num_copias + 1 WHERE id_libro = ?"
        return self.db.ejecutar_instruccion(sql, (id_libro,))