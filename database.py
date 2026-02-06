import sqlite3
from tkinter import messagebox

class ConexionDB:
    def __init__(self):
        self.base_datos = "biblioteca.db" 
        self.conexion = None
        self.cursor = None
        self._crear_tablas()

    def conectar(self):
        try:
            self.conexion = sqlite3.connect(self.base_datos)
            self.conexion.execute("PRAGMA foreign_keys = ON")
            self.cursor = self.conexion.cursor()
            return True
        except sqlite3.Error as e:
            messagebox.showerror("Error BD", f"Error al conectar: {e}")
            return False

    def desconectar(self):
        if self.conexion:
            self.conexion.close()

    def ejecutar_instruccion(self, sql, parametros=()):
        """Ejecuta INSERT, UPDATE, DELETE y retorna el ID"""
        if self.conectar():
            try:
                self.cursor.execute(sql, parametros)
                self.conexion.commit()
                return self.cursor.lastrowid or True
            except sqlite3.Error as e:
                messagebox.showerror("Error SQL", f"Error al ejecutar: {e}")
                return False
            finally:
                self.desconectar()
        return False

    def ejecutar_consulta(self, sql, parametros=()):
        """Ejecuta SELECT"""
        datos = []
        if self.conectar():
            try:
                self.cursor.execute(sql, parametros)
                datos = self.cursor.fetchall()
            except sqlite3.Error as e:
                messagebox.showerror("Error SQL", f"Error al consultar: {e}")
            finally:
                self.desconectar()
        return datos

    def _crear_tablas(self):
        """Crea las tablas con tipos DATE según recomendación del profesor"""
        if self.conectar():
            try:
                # TABLA AUTOR
                self.cursor.execute("""
                    CREATE TABLE IF NOT EXISTS autores (
                        id_autor INTEGER PRIMARY KEY AUTOINCREMENT,
                        nombre TEXT NOT NULL,
                        apellido TEXT NOT NULL
                    )
                """)

                # TABLA LIBRO
                self.cursor.execute("""
                    CREATE TABLE IF NOT EXISTS libros (
                        id_libro INTEGER PRIMARY KEY AUTOINCREMENT,
                        titulo TEXT NOT NULL,
                        anio_impresion TEXT, 
                        isbn TEXT,
                        num_copias INTEGER,
                        edicion TEXT,
                        editorial TEXT,
                        codigo TEXT
                    )
                """)

                # TABLA AUTOR_LIBRO
                self.cursor.execute("""
                    CREATE TABLE IF NOT EXISTS autor_libro (
                        id_autor INTEGER,
                        id_libro INTEGER,
                        PRIMARY KEY (id_autor, id_libro),
                        FOREIGN KEY (id_autor) REFERENCES autores(id_autor) ON DELETE CASCADE,
                        FOREIGN KEY (id_libro) REFERENCES libros(id_libro) ON DELETE CASCADE
                    )
                """)

                # TABLA USUARIO - AQUI CAMBIAMOS A DATE
                self.cursor.execute("""
                    CREATE TABLE IF NOT EXISTS usuarios (
                        id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
                        nombre TEXT NOT NULL,
                        apellido TEXT NOT NULL,
                        meses_vencidos INTEGER,
                        cuota TEXT,
                        direccion TEXT,
                        telefono TEXT,
                        fecha_nacimiento DATE,  
                        fecha_inscripcion DATE, 
                        fecha_vigencia DATE,     
                        monto_cuota TEXT
                    )
                """)

                # TABLA PRESTAMO 
                self.cursor.execute("""
                    CREATE TABLE IF NOT EXISTS prestamos (
                        id_prestamo INTEGER PRIMARY KEY AUTOINCREMENT,
                        estado TEXT,
                        fecha_devolucion DATE,        
                        fecha_prestamo DATE,          
                        fecha_limite DATE,            
                        fecha_devolucion_real DATE,   
                        id_usuario INTEGER,
                        id_libro INTEGER,
                        FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario),
                        FOREIGN KEY (id_libro) REFERENCES libros(id_libro)
                    )
                """)

                # TABLA RESERVA
                self.cursor.execute("""
                    CREATE TABLE IF NOT EXISTS reservas (
                        id_reserva INTEGER PRIMARY KEY AUTOINCREMENT,
                        estado TEXT,
                        fecha_reserva DATE,          
                        id_libro INTEGER,
                        id_usuario INTEGER,
                        FOREIGN KEY (id_libro) REFERENCES libros(id_libro),
                        FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario)
                    )
                """)

                # TABLA RECOMENDACIONES
                self.cursor.execute("""
                    CREATE TABLE IF NOT EXISTS recomendaciones (
                        id_recomendacion INTEGER PRIMARY KEY AUTOINCREMENT,
                        motivo TEXT,
                        calificacion INTEGER,
                        id_libro INTEGER,
                        id_usuario INTEGER,
                        FOREIGN KEY (id_libro) REFERENCES libros(id_libro),
                        FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario)
                    )
                """)

                self.conexion.commit()
            except sqlite3.Error as e:
                messagebox.showerror("Error Inicialización", f"No se pudieron crear las tablas: {e}")
            finally:
                self.desconectar()