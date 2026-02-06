import tkinter as tk
from tkinter import ttk, messagebox
import uuid
from controllers.AdminRecomendaciones import AdminRecomendaciones
from controllers.AdminLibros import AdminLibros
from controllers.AdminUsuarios import AdminUsuarios
from models.Recomendaciones import Recomendaciones

class RecomendacionesScreen(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Gestión de Recomendaciones (Normalizado)")
        self.geometry("1000x600")
        self.controller = AdminRecomendaciones()
        self.ctrl_libros, self.ctrl_usuarios = AdminLibros(), AdminUsuarios()
        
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

        tk.Label(frame_form, text="Usuario:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky="e", padx=10)
        self.combo_usuarios = ttk.Combobox(frame_form, state="readonly")
        self.combo_usuarios.grid(row=0, column=1, sticky="ew", padx=10)

        tk.Label(frame_form, text="Libro:", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky="e", padx=10)
        self.combo_libros = ttk.Combobox(frame_form, state="readonly")
        self.combo_libros.grid(row=1, column=1, sticky="ew", padx=10)

        tk.Label(frame_form, text="Motivo:", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky="e", padx=10)
        self.entry_motivo = tk.Entry(frame_form)
        self.entry_motivo.grid(row=2, column=1, sticky="ew", padx=10)

        # NUEVO: Calificación
        tk.Label(frame_form, text="Calificación (1-5):", font=("Arial", 10, "bold")).grid(row=3, column=0, sticky="e", padx=10)
        self.spin_calif = tk.Spinbox(frame_form, from_=1, to=5, state="readonly")
        self.spin_calif.grid(row=3, column=1, sticky="ew", padx=10)
        
        self.refrescar_combos()

        frame_btns = tk.Frame(frame_form)
        frame_btns.grid(row=4, column=1, sticky="e", pady=15)

        self.btn_guardar = tk.Button(frame_btns, text="Guardar", bg="#f1c40f", command=self.guardar)
        self.btn_guardar.pack(side="left", padx=5)
        tk.Button(frame_btns, text="Editar", bg="#e67e22", fg="white", command=self.cargar_edicion).pack(side="left", padx=5)
        tk.Button(frame_btns, text="Eliminar", bg="#e74c3c", fg="white", command=self.eliminar).pack(side="left", padx=5)
        tk.Button(frame_btns, text="Limpiar", command=self.limpiar).pack(side="left", padx=5)
        tk.Button(frame_btns, text="⬅ Volver", bg="#34495e", fg="white", command=self.destroy).pack(side="left", padx=15)

        frame_tabla = tk.Frame(main_frame)
        frame_tabla.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(frame_tabla, columns=("ID", "Usuario", "Libro", "Motivo", "Calif"), show="headings")
        for c in ("ID", "Usuario", "Libro", "Motivo", "Calif"): self.tree.heading(c, text=c)
        self.tree.pack(fill="both", expand=True)
        self.cargar_tabla()

    def refrescar_combos(self):
        libros = self.ctrl_libros.obtener_todos()
        self.mapa_libros = {l.titulo: l.id_libro for l in libros}
        self.combo_libros['values'] = list(self.mapa_libros.keys())

        usuarios = self.ctrl_usuarios.obtener_todos()
        self.mapa_usuarios = {f"{u.nombre} {u.apellido}": u.id_usuario for u in usuarios}
        self.combo_usuarios['values'] = list(self.mapa_usuarios.keys())

    def guardar(self):
        nom_usu, nom_lib = self.combo_usuarios.get(), self.combo_libros.get()
        mot = self.entry_motivo.get()
        calif = self.spin_calif.get()
        
        if nom_usu and nom_lib and mot:
            id_usu = self.mapa_usuarios[nom_usu]
            id_lib = self.mapa_libros[nom_lib]
            
            if self.id_editar:
                r = Recomendaciones(self.id_editar, id_usu, id_lib, mot, int(calif))
                self.controller.actualizar(r)
                messagebox.showinfo("Éxito", "Actualizado.")
            else:
                r = Recomendaciones(None, id_usu, id_lib, mot, int(calif))
                self.controller.guardar(r)
                messagebox.showinfo("Éxito", "Guardado.")
            
            self.cargar_tabla()
            self.limpiar()
        else: messagebox.showwarning("Aviso", "Llena todo.")

    def eliminar(self):
        sel = self.tree.selection()
        if sel and messagebox.askyesno("Confirmar", "¿Eliminar?"):
            self.controller.eliminar(self.tree.item(sel)['values'][0])
            self.cargar_tabla()

    def cargar_edicion(self):
        sel = self.tree.selection()
        if sel:
            vals = self.tree.item(sel)['values']
            self.id_editar = vals[0]
            self.combo_usuarios.set(vals[1])
            self.combo_libros.set(vals[2])
            self.entry_motivo.delete(0, tk.END)
            self.entry_motivo.insert(0, vals[3])
            self.btn_guardar.config(text="Actualizar")

    def limpiar(self):
        self.id_editar = None
        self.combo_usuarios.set('')
        self.combo_libros.set('')
        self.entry_motivo.delete(0, tk.END)
        self.btn_guardar.config(text="Guardar")

    def cargar_tabla(self):
        for i in self.tree.get_children(): self.tree.delete(i)
        for r in self.controller.obtener_todas():
            self.tree.insert("", "end", values=(r.id_rec, r.usuario, r.libro, r.motivo, r.calificacion))