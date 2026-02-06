import tkinter as tk
import os
from views.LibrosScreen import LibrosScreen
from views.UsuariosScreen import UsuariosScreen
from views.PrestamosScreen import PrestamosScreen
from views.ReservasScreen import ReservasScreen
from views.RecomendacionesScreen import RecomendacionesScreen

#clase principal de la aplicación
class MenuScreen(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Biblioteca - Menú Principal")

        self.geometry("900x570") 
        self.resizable(False, False)
        self.configure(bg="#f0f0f0") 
        self.crear_widgets()

    #construye el panel de control con sus botones 
    def crear_widgets(self):
        lbl_titulo = tk.Label(self, 
                              text="Sistema de Biblioteca", 
                              font=("Helvetica", 26, "bold"),
                              bg="#f0f0f0", 
                              fg="#333333")
        lbl_titulo.pack(side="top", pady=23) 

        #contenedor principal
        main_frame = tk.Frame(self, bg="#f0f0f0")
        main_frame.pack(fill="both", expand=True, padx=40, pady=10)

        # seccion izquierda, botones
        frame_izquierda = tk.Frame(main_frame, bg="#f0f0f0")
        frame_izquierda.pack(side="left", fill="both", expand=True)

        def crear_boton(texto, comando, color_bg):
            return tk.Button(
                frame_izquierda, 
                text=texto, 
                command=comando,
                font=("Arial", 11, "bold"),
                bg=color_bg,
                fg="white",
                activebackground="#3e4a59",
                activeforeground="white",
                cursor="hand2",
                bd=2.5,
                width=25, 
                height=2
            )
        
        #Libros Azul
        btn_libros = crear_boton("Gestionar Libros", self.abrir_libros, "#3498db")
        btn_libros.pack(pady=8)
        
        #Usuarios Verde
        btn_usuarios = crear_boton("Gestionar Usuarios", self.abrir_usuarios, "#2ecc71")
        btn_usuarios.pack(pady=8)

        #Préstamos Naranja
        btn_prestamos = crear_boton("Gestionar Préstamos", self.abrir_prestamos, "#e67e22")
        btn_prestamos.pack(pady=8)

        #Reservas Morado
        btn_reservas = crear_boton("Gestionar Reservas", self.abrir_reservas, "#9b59b6")
        btn_reservas.pack(pady=8)

        #Recomendaciones Amarillo
        btn_recom = crear_boton("Recomendaciones", self.abrir_recomendaciones, "#f1c40f")
        btn_recom.pack(pady=8)
            
        #Salir Rojo
        btn_salir = crear_boton("Salir", self.quit, "#e74c3c")
        btn_salir.pack(pady=20)

        #seccion derecha, logo
        frame_derecha = tk.Frame(main_frame, bg="#f0f0f0")
        frame_derecha.pack(side="right", fill="both", expand=True)

        ruta_logo = "assets/logo-biblioteca.png"
        
        #verificación si la imagen existe antes de intentar cargarla
        if os.path.exists(ruta_logo):
            try:
                imagen_cruda = tk.PhotoImage(file=ruta_logo)
                self.logo = imagen_cruda.subsample(2, 2) 
                lbl_logo = tk.Label(frame_derecha, image=self.logo, bg="#f0f0f0")
                lbl_logo.pack(expand=True, anchor="center", padx=10, pady=(0, 80))
            except Exception as e:
                print(f"Error: {e}")

    # Menu, funciones de navegacion
    def abrir_libros(self):
        LibrosScreen(self)

    def abrir_usuarios(self):
        UsuariosScreen(self)

    def abrir_prestamos(self):
        PrestamosScreen(self)

    def abrir_reservas(self):
        ReservasScreen(self)

    def abrir_recomendaciones(self):
        RecomendacionesScreen(self)