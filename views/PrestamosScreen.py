import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import datetime
from controllers.AdminPrestamos import AdminPrestamos
from controllers.AdminLibros import AdminLibros
from controllers.AdminUsuarios import AdminUsuarios
from models.Prestamo import Prestamo

class PrestamosScreen(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Gestión de Préstamos")
        self.geometry("1100x650")
        
        self.controller = AdminPrestamos()
        self.ctrl_libros = AdminLibros()
        self.ctrl_usuarios = AdminUsuarios()
        
        # Mapeos para guardar relación Nombre por ID
        self.mapa_libros = {}
        self.mapa_usuarios = {}

        self.transient(parent)
        self.grab_set()
        
        if not self.validar_datos_existentes():
            self.after(100, self.destroy)
            return
            
        self.crear_interfaz()

    def validar_datos_existentes(self):
        libros = self.ctrl_libros.obtener_todos()
        usuarios = self.ctrl_usuarios.obtener_todos()
        errores = []
        if not libros: errores.append("- No hay LIBROS registrados.")
        if not usuarios: errores.append("- No hay USUARIOS registrados.")
        if errores:
            messagebox.showerror("Datos insuficientes", "\n".join(errores))
            return False
        return True

    def crear_interfaz(self):
        main_frame = tk.Frame(self, padx=20, pady=20)
        main_frame.pack(fill="both", expand=True)

        frame_form = tk.Frame(main_frame)
        frame_form.pack(fill="x", pady=(0, 20))
        frame_form.columnconfigure(1, weight=1)

        tk.Label(frame_form, text="Libro:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky="e", padx=10, pady=8)
        self.combo_libros = ttk.Combobox(frame_form, state="readonly", font=("Arial", 10))
        self.combo_libros.grid(row=0, column=1, sticky="ew", padx=10, pady=8)

        tk.Label(frame_form, text="Usuario:", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky="e", padx=10, pady=8)
        self.combo_usuarios = ttk.Combobox(frame_form, state="readonly", font=("Arial", 10))
        self.combo_usuarios.grid(row=1, column=1, sticky="ew", padx=10, pady=8)

        tk.Label(frame_form, text="Fecha Límite:", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky="e", padx=10, pady=8)
        self.entry_fecha = DateEntry(frame_form, width=12, background='darkblue', 
                                     foreground='white', borderwidth=2, locale='es_ES', 
                                     date_pattern='dd/mm/yyyy')
        self.entry_fecha.grid(row=2, column=1, sticky="w", padx=10, pady=8)

        #botones
        frame_botones = tk.Frame(frame_form)
        frame_botones.grid(row=3, column=1, sticky="e", pady=15)

        tk.Button(frame_botones, text="Realizar préstamo", bg="#2ecc71", fg="white", font=("Arial", 10, "bold"), command=self.guardar_prestamo).pack(side="left", padx=5)
        tk.Button(frame_botones, text="Marcar como Devuelto", bg="#e74c3c", fg="white", font=("Arial", 10, "bold"), command=self.devolver_libro).pack(side="left", padx=5)
        tk.Button(frame_botones, text="↻ Actualizar Datos", bg="#3498db", fg="white", font=("Arial", 10, "bold"), command=self.refrescar_datos).pack(side="left", padx=5)
        tk.Button(frame_botones, text="⬅ Volver", bg="#34495e", fg="white", font=("Arial", 10, "bold"), command=self.destroy, width=10).pack(side="left", padx=15)

        frame_tabla = tk.Frame(main_frame)
        frame_tabla.pack(fill="both", expand=True)

        scrollbar = ttk.Scrollbar(frame_tabla)
        scrollbar.pack(side="right", fill="y")

        cols = ("ID", "Libro", "Usuario", "Fecha Salida", "Fecha Límite", "Fecha Dev. Real", "Estado")
        self.tree = ttk.Treeview(frame_tabla, columns=cols, show="headings", yscrollcommand=scrollbar.set)
        
        for col in cols:
            self.tree.heading(col, text=col)
            ancho = 40 if col == "ID" else 100 if "Fecha" in col else 140
            self.tree.column(col, width=ancho, anchor="center")

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.tree.yview)
        
        self.refrescar_datos()

    def refrescar_datos(self):
        libros = self.ctrl_libros.obtener_todos()
        self.mapa_libros = {l.titulo: l.id_libro for l in libros}
        self.combo_libros['values'] = list(self.mapa_libros.keys())

        usuarios = self.ctrl_usuarios.obtener_todos()
        self.mapa_usuarios = {f"{u.nombre} {u.apellido}": u.id_usuario for u in usuarios}
        self.combo_usuarios['values'] = list(self.mapa_usuarios.keys())
    
        self.cargar_tabla()

    def guardar_prestamo(self):
        nombre_libro = self.combo_libros.get()
        nombre_usuario = self.combo_usuarios.get()
        fecha_limite = self.entry_fecha.get()
        fecha_salida = datetime.now().strftime("%d/%m/%Y")

        if nombre_libro and nombre_usuario and fecha_limite:
            id_libro = self.mapa_libros[nombre_libro]
            id_usuario = self.mapa_usuarios[nombre_usuario]

            if self.controller.tiene_prestamo_activo(id_libro, id_usuario):
                messagebox.showwarning("Préstamo Duplicado", "El usuario ya tiene prestado este libro.")
                return 
            prestamo = Prestamo(id_libro, id_usuario, fecha_salida, fecha_limite)
            
            if self.controller.guardar(prestamo):
                messagebox.showinfo("Éxito", "Préstamo registrado.")
                self.refrescar_datos() 
                self.combo_libros.set('')
                self.combo_usuarios.set('')
            else:
                messagebox.showerror("Error", "No hay stock disponible.")
        else:
            messagebox.showwarning("Aviso", "Selecciona Libro y Usuario.")

    def devolver_libro(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Aviso", "Selecciona un préstamo.")
            return

        item = self.tree.item(seleccion)
        valores = item['values'] 
        id_prestamo_bd = valores[0]
        estado_actual = valores[6]

        if estado_actual == "Devuelto":
            messagebox.showinfo("Info", "Ya fue devuelto.")
            return

        if messagebox.askyesno("Confirmar", f"¿Devolver libro?"):
            p_obj = Prestamo(None, None, None, None, id_prestamo=id_prestamo_bd)

            if self.controller.finalizar_prestamo(p_obj):
                messagebox.showinfo("Éxito", "Libro devuelto.")
                self.refrescar_datos()
            else:
                messagebox.showerror("Error", "Error al devolver.")

    def cargar_tabla(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for p in self.controller.obtener_todos():
            self.tree.insert("", "end", values=(
                p.id_prestamo, p.libro, p.usuario, 
                p.fecha_salida, p.fecha_limite, p.fecha_devolucion_real, p.estado
            ))