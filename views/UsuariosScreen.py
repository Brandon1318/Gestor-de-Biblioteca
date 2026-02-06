import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
# Importamos el nuevo selector en lugar de tkcalendar
from views.SelectorFechaScreen import SelectorFechaScreen 
from controllers.AdminUsuarios import AdminUsuarios
from models.Usuario import Usuario

class UsuariosScreen(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Registrar Usuarios")
        self.geometry("1100x700") 
        self.controller = AdminUsuarios()
        
        self.id_usuario_editar = None
        
        self.transient(parent)
        self.grab_set()
        self.crear_interfaz()

    def crear_interfaz(self):
        main_frame = tk.Frame(self, padx=20, pady=20)
        main_frame.pack(fill="both", expand=True)

        # --- FORMULARIO ---
        frame_form = tk.Frame(main_frame)
        frame_form.pack(fill="x", pady=(0, 10))
        frame_form.columnconfigure(1, weight=1)

        self.campos_config = [
            ("Nombre:", "nombre"),
            ("Apellido:", "apellido"), 
            ("Dirección:", "direccion"),
            ("Teléfono:", "telefono"),
            ("Fecha nacimiento:", "fecha_nacimiento"),
            ("Fecha inscripción:", "fecha_inscripcion"),
            ("Fecha vigencia:", "fecha_vigencia"),
            ("ID Cuota:", "id_cuota"),
            ("Monto Cuota ($):", "monto_cuota"),
            ("Meses Vencidos:", "meses_vencidos")
        ]
        
        self.entradas = {}

        for i, (label_text, key) in enumerate(self.campos_config):
            lbl = tk.Label(frame_form, text=label_text, font=("Arial", 10, "bold"))
            lbl.grid(row=i, column=0, sticky="e", padx=10, pady=5)

            if "fecha" in key:
                # CAMBIO: Usamos SelectorFecha (Combos Día/Mes/Año)
                # start_year=1950 permite ir atrás rápido para fechas de nacimiento
                entry = SelectorFechaScreen(frame_form, start_year=1950, end_year=2030)
                entry.grid(row=i, column=1, sticky="w", padx=10, pady=5)
            else:
                entry = tk.Entry(frame_form, font=("Arial", 10))
                entry.grid(row=i, column=1, sticky="ew", padx=10, pady=5)
                
                if key == "meses_vencidos": entry.insert(0, "0")
                if key == "monto_cuota": entry.insert(0, "0.00")

            self.entradas[key] = entry

        # --- BOTONES ---
        frame_botones = tk.Frame(frame_form)
        frame_botones.grid(row=len(self.campos_config), column=1, sticky="e", padx=10, pady=15)

        self.btn_guardar = tk.Button(frame_botones, text="Guardar", bg="#3498db", fg="white", 
                                font=("Arial", 10, "bold"), cursor="hand2",
                                command=self.guardar_usuario, width=12)
        self.btn_guardar.pack(side="left", padx=5)

        tk.Button(frame_botones, text="Editar Selec.", bg="#e67e22", fg="white", font=("Arial", 10, "bold"), command=self.cargar_datos_edicion, width=12).pack(side="left", padx=5)
        tk.Button(frame_botones, text="Eliminar", bg="#e74c3c", fg="white", font=("Arial", 10, "bold"), command=self.eliminar_usuario, width=12).pack(side="left", padx=5)
        tk.Button(frame_botones, text="Limpiar", bg="#95a5a6", fg="white", font=("Arial", 10, "bold"), command=self.limpiar_formulario, width=10).pack(side="left", padx=5)
        tk.Button(frame_botones, text="⬅ Volver", bg="#34495e", fg="white", font=("Arial", 10, "bold"), command=self.destroy, width=10).pack(side="left", padx=15)

        # --- TABLA ---
        lbl_tabla = tk.Label(main_frame, text="Listado de Usuarios", font=("Arial", 11, "bold"))
        lbl_tabla.pack(anchor="w", pady=(0, 5))
        frame_tabla = tk.Frame(main_frame)
        frame_tabla.pack(fill="both", expand=True)

        scroll_y = ttk.Scrollbar(frame_tabla, orient="vertical")
        scroll_y.pack(side="right", fill="y")
        scroll_x = ttk.Scrollbar(frame_tabla, orient="horizontal")
        scroll_x.pack(side="bottom", fill="x")

        columnas = ["id_usuario"] + [key for _, key in self.campos_config]
        
        self.tree = ttk.Treeview(frame_tabla, columns=columnas, show="headings", 
                                 yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        
        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)

        self.tree.heading("id_usuario", text="ID")
        self.tree.column("id_usuario", width=50, anchor="center")

        for label_text, key in self.campos_config:
            self.tree.heading(key, text=label_text.replace(":", ""))
            self.tree.column(key, width=100, anchor="center") 

        self.tree.pack(side="left", fill="both", expand=True)
        self.cargar_tabla()

    def guardar_usuario(self):
        # CAMBIO: Usamos lógica condicional para obtener datos
        datos = {}
        for k, v in self.entradas.items():
            if "fecha" in k:
                # SelectorFecha tiene el método especial get_date()
                datos[k] = v.get_date() # Retorna "YYYY-MM-DD"
            else:
                datos[k] = v.get()
        
        if all(datos.values()):
            try:
                usuario = Usuario(
                    datos["nombre"], datos["apellido"], datos["direccion"], datos["telefono"],
                    datos["fecha_nacimiento"], datos["fecha_inscripcion"], datos["fecha_vigencia"],
                    datos["id_cuota"], datos["monto_cuota"], int(datos["meses_vencidos"])
                )
                
                if self.id_usuario_editar is None:
                    self.controller.guardar(usuario)
                    messagebox.showinfo("Éxito", "Usuario registrado.")
                else:
                    usuario.id_usuario = self.id_usuario_editar
                    self.controller.actualizar(usuario)
                    messagebox.showinfo("Éxito", "Usuario actualizado.")
                    self.btn_guardar.config(text="Guardar", bg="#3498db") 
                    self.id_usuario_editar = None
                
                self.cargar_tabla()
                self.limpiar_formulario()

            except ValueError:
                messagebox.showerror("Error", "Meses Vencidos debe ser número.")
        else:
            messagebox.showwarning("Aviso", "Todos los campos son obligatorios")

    def cargar_datos_edicion(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Aviso", "Selecciona un usuario.")
            return

        item = self.tree.item(seleccion)
        valores = item['values']
        self.id_usuario_editar = valores[0]

        idx = 1
        for key in self.entradas:
            entrada = self.entradas[key]
            valor_tabla = valores[idx] # Viene como "YYYY-MM-DD" de la BD
            
            if "fecha" in key:
                # CAMBIO: SelectorFecha usa set_date con el string directo
                entrada.set_date(str(valor_tabla))
            else:
                entrada.delete(0, tk.END)
                entrada.insert(0, str(valor_tabla))
            idx += 1
            
        self.btn_guardar.config(text="Actualizar", bg="#e67e22")

    def eliminar_usuario(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Aviso", "Selecciona un usuario.")
            return
        
        item = self.tree.item(seleccion)
        id_usuario = item['values'][0]
        nombre = item['values'][1]

        if messagebox.askyesno("Confirmar", f"¿Eliminar a '{nombre}'?"):
            self.controller.eliminar(id_usuario)
            self.cargar_tabla()
            self.limpiar_formulario()
            messagebox.showinfo("Eliminado", "Usuario eliminado.")

    def limpiar_formulario(self):
        hoy_str = datetime.now().strftime("%Y-%m-%d")
        for key, entry in self.entradas.items():
            if "fecha" in key:
                entry.set_date(hoy_str)
            else:
                entry.delete(0, tk.END)
        
        self.entradas["meses_vencidos"].insert(0, "0")
        self.entradas["monto_cuota"].insert(0, "0.00")
        self.id_usuario_editar = None
        self.btn_guardar.config(text="Guardar", bg="#3498db")
        
    def cargar_tabla(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for u in self.controller.obtener_todos():
            self.tree.insert("", "end", values=(
                u.id_usuario,
                u.nombre, u.apellido, u.direccion, u.telefono, 
                u.fecha_nacimiento, u.fecha_inscripcion, u.fecha_vigencia,
                u.id_cuota, u.monto_cuota, u.meses_vencidos
            ))