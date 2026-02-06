import tkinter as tk
from tkinter import ttk, messagebox
from controllers.AdminLibros import AdminLibros
from models.Libro import Libro

class LibrosScreen(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Registrar Libros")
        self.geometry("1100x700")
        self.controller = AdminLibros()
        self.id_editar = None 
        
        self.transient(parent)
        self.grab_set()
        self.crear_interfaz()

    def crear_interfaz(self):
        main_frame = tk.Frame(self, padx=20, pady=20)
        main_frame.pack(fill="both", expand=True)

        #formulario
        frame_form = tk.Frame(main_frame) 
        frame_form.pack(fill="x", pady=(0, 10))
        frame_form.columnconfigure(1, weight=1)

        #campos r según normalización
        self.campos_config = [
            ("Codigo:", "codigo"), 
            ("Título:", "titulo"), 
            ("Autor(es) [sep. comas]:", "autores"),
            ("ISBN:", "isbn"), 
            ("Edición:", "edicion"), 
            ("Editorial:", "editorial"),
            ("Año Impresión:", "anio_impresion"), 
            ("Num. Copias:", "num_copias")        
        ]
        self.entradas = {}

        for i, (label_text, key) in enumerate(self.campos_config):
            tk.Label(frame_form, text=label_text, font=("Arial", 10, "bold")).grid(row=i, column=0, sticky="e", padx=10, pady=5)
            entry = tk.Entry(frame_form, font=("Arial", 10))
            entry.grid(row=i, column=1, sticky="ew", padx=10, pady=5)
            self.entradas[key] = entry

        #botones
        frame_botones = tk.Frame(frame_form)
        frame_botones.grid(row=len(self.campos_config), column=1, sticky="e", padx=10, pady=15)

        self.btn_guardar = tk.Button(frame_botones, text="Guardar", bg="#3498db", fg="white", font=("Arial", 10, "bold"), command=self.guardar_libro, width=12)
        self.btn_guardar.pack(side="left", padx=5)

        tk.Button(frame_botones, text="Editar Selec.", bg="#e67e22", fg="white", font=("Arial", 10, "bold"), command=self.cargar_datos_edicion, width=12).pack(side="left", padx=5)
        tk.Button(frame_botones, text="Eliminar", bg="#e74c3c", fg="white", font=("Arial", 10, "bold"), command=self.eliminar_libro, width=12).pack(side="left", padx=5)
        tk.Button(frame_botones, text="Limpiar", bg="#95a5a6", fg="white", font=("Arial", 10, "bold"), command=self.limpiar_formulario, width=10).pack(side="left", padx=5)
        tk.Button(frame_botones, text="⬅ Volver", bg="#34495e", fg="white", font=("Arial", 10, "bold"), command=self.destroy, width=10).pack(side="left", padx=15)

        #tabla
        lbl_tabla = tk.Label(main_frame, text="Listado de Libros", font=("Arial", 11, "bold"))
        lbl_tabla.pack(anchor="w", pady=(0, 5))

        frame_tabla = tk.Frame(main_frame)
        frame_tabla.pack(fill="both", expand=True)

        scroll_y = ttk.Scrollbar(frame_tabla, orient="vertical")
        scroll_y.pack(side="right", fill="y")
        scroll_x = ttk.Scrollbar(frame_tabla, orient="horizontal")
        scroll_x.pack(side="bottom", fill="x")

        columnas = ["id_libro"] + [key for _, key in self.campos_config]
        self.tree = ttk.Treeview(frame_tabla, columns=columnas, show="headings", yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        
        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)

        self.tree.heading("id_libro", text="ID")
        self.tree.column("id_libro", width=40, anchor="center")
        
        for label_text, key in self.campos_config:
            self.tree.heading(key, text=label_text.replace(":", "").replace(" [sep. comas]", ""))
            self.tree.column(key, width=120)

        self.tree.pack(side="left", fill="both", expand=True)
        self.cargar_tabla()

    def guardar_libro(self):
        datos = {k: v.get() for k, v in self.entradas.items()}
        if all(datos.values()):
            try:
                libro = Libro(
                    codigo=datos["codigo"], 
                    titulo=datos["titulo"], 
                    autores=datos["autores"], 
                    isbn=datos["isbn"], 
                    edicion=datos["edicion"], 
                    editorial=datos["editorial"], 
                    anio_impresion=datos["anio_impresion"], 
                    num_copias=int(datos["num_copias"])
                )
                
                if self.id_editar:
                    libro.id_libro = self.id_editar
                    self.controller.actualizar(libro)
                    messagebox.showinfo("Éxito", "Libro actualizado.")
                else:
                    self.controller.guardar(libro)
                    messagebox.showinfo("Éxito", "Libro registrado.")
                
                self.cargar_tabla()
                self.limpiar_formulario()
            except ValueError:
                messagebox.showerror("Error", "Copias debe ser número.")
        else:
            messagebox.showwarning("Aviso", "Todos los campos son obligatorios")

    def cargar_datos_edicion(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecciona un libro.")
            return
        valores = self.tree.item(sel)['values']
        self.id_editar = valores[0]
        
        idx = 1
        for key in self.entradas:
            self.entradas[key].delete(0, tk.END)
            self.entradas[key].insert(0, str(valores[idx]))
            idx += 1
        self.btn_guardar.config(text="Actualizar", bg="#e67e22")

    def eliminar_libro(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecciona un libro.")
            return
        valores = self.tree.item(sel)['values']
        if messagebox.askyesno("Confirmar", f"¿Eliminar '{valores[2]}'?"):
            self.controller.eliminar(valores[0])
            self.cargar_tabla()
            self.limpiar_formulario()

    def limpiar_formulario(self):
        for entry in self.entradas.values(): entry.delete(0, tk.END)
        self.id_editar = None
        self.btn_guardar.config(text="Guardar", bg="#3498db")

    def cargar_tabla(self):
        for item in self.tree.get_children(): self.tree.delete(item)
        for l in self.controller.obtener_todos():
            self.tree.insert("", "end", values=(l.id_libro, l.codigo, l.titulo, l.autores, l.isbn, l.edicion, l.editorial, l.anio_impresion, l.num_copias))