import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from controllers.AdminReservas import AdminReservas
from controllers.AdminLibros import AdminLibros
from controllers.AdminUsuarios import AdminUsuarios
from models.Reservas import Reserva

class ReservasScreen(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Gestión de Reservas (Normalizado)")
        self.geometry("1000x600")
        self.controller = AdminReservas()
        self.ctrl_libros = AdminLibros()
        self.ctrl_usuarios = AdminUsuarios()
        
        self.mapa_libros = {}
        self.mapa_usuarios = {}
        
        self.id_editar = None
        self.transient(parent)
        self.grab_set()
        self.crear_interfaz()

    def crear_interfaz(self):
        main_frame = tk.Frame(self, padx=20, pady=20)
        main_frame.pack(fill="both", expand=True)

        frame_form = tk.Frame(main_frame)
        frame_form.pack(fill="x", pady=(0, 20))
        frame_form.columnconfigure(1, weight=1)

        tk.Label(frame_form, text="Libro:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky="e", padx=10)
        self.combo_libros = ttk.Combobox(frame_form, state="readonly")
        self.combo_libros.grid(row=0, column=1, sticky="ew", padx=10)

        tk.Label(frame_form, text="Usuario:", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky="e", padx=10)
        self.combo_usuarios = ttk.Combobox(frame_form, state="readonly")
        self.combo_usuarios.grid(row=1, column=1, sticky="ew", padx=10)

        # Llenar combos
        self.refrescar_combos()

        frame_botones = tk.Frame(frame_form)
        frame_botones.grid(row=2, column=1, sticky="e", pady=15)

        self.btn_reservar = tk.Button(frame_botones, text="Generar Reserva", bg="#9b59b6", fg="white", font=("Arial", 10, "bold"), command=self.guardar_reserva)
        self.btn_reservar.pack(side="left", padx=5)

        tk.Button(frame_botones, text="Cancelar (Estado)", bg="#7f8c8d", fg="white", font=("Arial", 10, "bold"), command=self.cancelar_reserva).pack(side="left", padx=5)
        tk.Button(frame_botones, text="Editar", bg="#e67e22", fg="white", font=("Arial", 10, "bold"), command=self.cargar_edicion).pack(side="left", padx=5)
        tk.Button(frame_botones, text="Eliminar", bg="#e74c3c", fg="white", font=("Arial", 10, "bold"), command=self.eliminar_registro).pack(side="left", padx=5)
        tk.Button(frame_botones, text="Limpiar", bg="#95a5a6", fg="white", font=("Arial", 10, "bold"), command=self.limpiar).pack(side="left", padx=5)
        tk.Button(frame_botones, text="⬅ Volver", bg="#34495e", fg="white", font=("Arial", 10, "bold"), command=self.destroy, width=10).pack(side="left", padx=15)

        frame_tabla = tk.Frame(main_frame)
        frame_tabla.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(frame_tabla, columns=("ID", "Libro", "Usuario", "Fecha", "Estado"), show="headings")
        for col in ("ID", "Libro", "Usuario", "Fecha", "Estado"):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        self.tree.pack(fill="both", expand=True)
        self.cargar_tabla()

    def refrescar_combos(self):
        libros = self.ctrl_libros.obtener_todos()
        self.mapa_libros = {l.titulo: l.id_libro for l in libros}
        self.combo_libros['values'] = list(self.mapa_libros.keys())

        usuarios = self.ctrl_usuarios.obtener_todos()
        self.mapa_usuarios = {f"{u.nombre} {u.apellido}": u.id_usuario for u in usuarios}
        self.combo_usuarios['values'] = list(self.mapa_usuarios.keys())

    def guardar_reserva(self):
        nombre_libro = self.combo_libros.get()
        nombre_usuario = self.combo_usuarios.get()
        fecha = datetime.now().strftime("%d/%m/%Y")
        
        if nombre_libro and nombre_usuario:
            id_libro = self.mapa_libros[nombre_libro]
            id_usuario = self.mapa_usuarios[nombre_usuario]

            if self.id_editar:
                item = self.tree.selection()[0]
                fecha_orig = self.tree.item(item)['values'][3]
                estado_orig = self.tree.item(item)['values'][4]
                r = Reserva(id_libro, id_usuario, fecha_orig, estado_orig, id_reserva=self.id_editar)
                self.controller.actualizar(r)
                messagebox.showinfo("Éxito", "Actualizada.")
            else:
                estado = self.controller.verificar_estado_usuario_libro(id_libro, id_usuario)
                if estado != "OK":
                    messagebox.showwarning("Aviso", f"Conflicto: Estado actual es {estado}.")
                    return
                r = Reserva(id_libro, id_usuario, fecha)
                self.controller.guardar(r)
                messagebox.showinfo("Éxito", "Reserva Creada.")
            
            self.cargar_tabla()
            self.limpiar()
        else:
            messagebox.showwarning("Aviso", "Selecciona todo.")

    def cancelar_reserva(self):
        sel = self.tree.selection()
        if sel:
            vals = self.tree.item(sel)['values']
            r = Reserva(None, None, None, id_reserva=vals[0])
            self.controller.cambiar_estado(r, "Cancelada")
            self.cargar_tabla()

    def eliminar_registro(self):
        sel = self.tree.selection()
        if sel and messagebox.askyesno("Confirmar", "¿Eliminar?"):
            self.controller.eliminar(self.tree.item(sel)['values'][0])
            self.cargar_tabla()
            self.limpiar()

    def cargar_edicion(self):
        sel = self.tree.selection()
        if sel:
            vals = self.tree.item(sel)['values']
            self.id_editar = vals[0]
            self.combo_libros.set(vals[1])
            self.combo_usuarios.set(vals[2])
            self.btn_reservar.config(text="Actualizar", bg="#e67e22")

    def limpiar(self):
        self.id_editar = None
        self.combo_libros.set('')
        self.combo_usuarios.set('')
        self.btn_reservar.config(text="Generar Reserva", bg="#9b59b6")

    def cargar_tabla(self):
        for i in self.tree.get_children(): self.tree.delete(i)
        for r in self.controller.obtener_todas():
            self.tree.insert("", "end", values=(r.id_reserva, r.libro, r.usuario, r.fecha_reserva, r.estado))