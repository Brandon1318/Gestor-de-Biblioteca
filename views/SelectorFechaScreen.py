import tkinter as tk
from tkinter import ttk
from datetime import datetime

class SelectorFechaScreen(tk.Frame):
    def __init__(self, parent, start_year=1950, end_year=2030):
        super().__init__(parent)
        self.dia_var = tk.StringVar()
        self.mes_var = tk.StringVar()
        self.anio_var = tk.StringVar()

        # Configurar columnas
        self.columnconfigure(0, weight=1) # Día
        self.columnconfigure(1, weight=1) # Mes
        self.columnconfigure(2, weight=1) # Año

        # --- COMBOS ---
        # 1. Día (1-31)
        dias = [str(i).zfill(2) for i in range(1, 32)]
        self.cb_dia = ttk.Combobox(self, values=dias, textvariable=self.dia_var, width=3, state="readonly")
        self.cb_dia.grid(row=0, column=0, padx=(0, 2))
        self.cb_dia.set("01")

        # 2. Mes
        meses = ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12"]
        self.cb_mes = ttk.Combobox(self, values=meses, textvariable=self.mes_var, width=3, state="readonly")
        self.cb_mes.grid(row=0, column=1, padx=2)
        self.cb_mes.set("01")

        # 3. Año (Rango amplio)
        anios = [str(i) for i in range(end_year, start_year - 1, -1)]
        self.cb_anio = ttk.Combobox(self, values=anios, textvariable=self.anio_var, width=5, state="readonly")
        self.cb_anio.grid(row=0, column=2, padx=(2, 0))
        self.cb_anio.set(str(datetime.now().year))

    def get_date(self):
        """Devuelve la fecha en formato SQL estándar: YYYY-MM-DD"""
        return f"{self.anio_var.get()}-{self.mes_var.get()}-{self.dia_var.get()}"

    def set_date(self, fecha_str):
        """Recibe una fecha YYYY-MM-DD o DD/MM/YYYY y ajusta los combos"""
        if not fecha_str: return
        
        try:
            # Intentamos detectar el formato
            if "-" in fecha_str: # Formato YYYY-MM-DD
                parts = fecha_str.split("-")
                anio, mes, dia = parts[0], parts[1], parts[2]
            elif "/" in fecha_str: # Formato DD/MM/YYYY
                parts = fecha_str.split("/")
                dia, mes, anio = parts[0], parts[1], parts[2]
            else:
                return

            self.dia_var.set(dia.zfill(2))
            self.mes_var.set(mes.zfill(2))
            self.anio_var.set(anio)
        except Exception as e:
            print(f"Error seteando fecha: {e}")