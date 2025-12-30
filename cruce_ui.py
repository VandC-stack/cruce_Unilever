import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import json
from pathlib import Path
from cruce_core import ejecutar_cruce
import math
from datetime import datetime

# =========================
# CONFIG RUTAS SISTEMA
# =========================

APP_DIR = Path.home() / "AppData" / "Roaming" / "UnileverCruce"
CONFIG_FILE = APP_DIR / "config.json"

def cargar_config():
    if CONFIG_FILE.exists():
        return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    return {}

def guardar_config(data):
    APP_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(data, indent=4), encoding="utf-8")

# =========================
# RELOJ ANALÓGICO
# =========================

class RelojAnalogico(tk.Canvas):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.radio = 80
        self.centro_x = self.radio + 10
        self.centro_y = self.radio + 10
        self.actualizar()

    def actualizar(self):
        self.delete("all")
        
        # Fondo del reloj
        self.create_oval(
            self.centro_x - self.radio,
            self.centro_y - self.radio,
            self.centro_x + self.radio,
            self.centro_y + self.radio,
            fill="#ffffff",
            outline="#282828",
            width=3
        )

        # Marcas de horas
        for i in range(12):
            angulo = math.radians(i * 30 - 90)
            x1 = self.centro_x + (self.radio - 15) * math.cos(angulo)
            y1 = self.centro_y + (self.radio - 15) * math.sin(angulo)
            x2 = self.centro_x + (self.radio - 8) * math.cos(angulo)
            y2 = self.centro_y + (self.radio - 8) * math.sin(angulo)
            
            width = 3 if i % 3 == 0 else 2
            self.create_line(x1, y1, x2, y2, fill="#282828", width=width)

        # Obtener tiempo actual
        ahora = datetime.now()
        horas = ahora.hour % 12
        minutos = ahora.minute
        segundos = ahora.second

        # Manecilla de horas
        angulo_h = math.radians((horas * 30 + minutos * 0.5) - 90)
        x_h = self.centro_x + (self.radio * 0.5) * math.cos(angulo_h)
        y_h = self.centro_y + (self.radio * 0.5) * math.sin(angulo_h)
        self.create_line(
            self.centro_x, self.centro_y, x_h, y_h,
            fill="#282828", width=6, capstyle="round"
        )

        # Manecilla de minutos
        angulo_m = math.radians(minutos * 6 - 90)
        x_m = self.centro_x + (self.radio * 0.7) * math.cos(angulo_m)
        y_m = self.centro_y + (self.radio * 0.7) * math.sin(angulo_m)
        self.create_line(
            self.centro_x, self.centro_y, x_m, y_m,
            fill="#4b4b4b", width=4, capstyle="round"
        )

        # Manecilla de segundos
        angulo_s = math.radians(segundos * 6 - 90)
        x_s = self.centro_x + (self.radio * 0.8) * math.cos(angulo_s)
        y_s = self.centro_y + (self.radio * 0.8) * math.sin(angulo_s)
        self.create_line(
            self.centro_x, self.centro_y, x_s, y_s,
            fill="#ECD925", width=2, capstyle="round"
        )

        # Centro del reloj
        self.create_oval(
            self.centro_x - 5, self.centro_y - 5,
            self.centro_x + 5, self.centro_y + 5,
            fill="#ECD925", outline="#282828", width=2
        )

        # Actualizar cada segundo
        self.after(1000, self.actualizar)

# =========================
# UI MODERNA
# =========================

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cruce de Datos")
        self.geometry("620x580")
        self.resizable(False, False)
        self.configure(bg="#f0f0f0")

        self.config_data = cargar_config()

        self.layout_path = tk.StringVar(value=self.config_data.get("layout", ""))
        self.plan_path = tk.StringVar(value=self.config_data.get("plan", ""))
        self.out_path = tk.StringVar(value=self.config_data.get("out", ""))

        self._build_ui()

    def _build_ui(self):
        # Header
        header = tk.Frame(self, bg="#282828", height=80)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="📄 Match de solicitudes",
            font=("Segoe UI", 20, "bold"),
            bg="#282828",
            fg="white"
        ).pack(pady=20)

        # Contenedor principal con dos columnas
        main_container = tk.Frame(self, bg="#f0f0f0")
        main_container.pack(fill="both", expand=True, padx=30, pady=20)

        # Columna izquierda - Formulario
        left_frame = tk.Frame(main_container, bg="#f0f0f0")
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 20))

        # Archivos
        self._crear_campo(left_frame, "📄 Archivo Layout", self.layout_path, self.sel_layout, 0)
        self._crear_campo(left_frame, "📋 Plan de importación", self.plan_path, self.sel_plan, 1)
        self._crear_campo(left_frame, "💾 Archivo de salida", self.out_path, self.sel_out, 2, is_save=True)

        # Separador
        ttk.Separator(left_frame, orient="horizontal").grid(
            row=3, column=0, columnspan=3, sticky="ew", pady=20
        )

        # Botón de ejecución
        btn_frame = tk.Frame(left_frame, bg="#f0f0f0")
        btn_frame.grid(row=4, column=0, columnspan=3, pady=10)

        self.btn_ejecutar = tk.Button(
            btn_frame,
            text="▶  INICIAR CRUCE",
            font=("Segoe UI", 12, "bold"),
            bg="#B8AA00",
            fg="white",
            activebackground="#ECD925",
            activeforeground="white",
            cursor="hand2",
            relief="flat",
            padx=40,
            pady=15,
            command=self.ejecutar
        )
        self.btn_ejecutar.pack()

        # Efecto hover en botón
        self.btn_ejecutar.bind("<Enter>", lambda e: self.btn_ejecutar.config(bg="#ECD925"))
        self.btn_ejecutar.bind("<Leave>", lambda e: self.btn_ejecutar.config(bg="#B8AA00"))

        # Columna derecha - Reloj
        right_frame = tk.Frame(main_container, bg="#f0f0f0", width=250)
        right_frame.pack(side="right", fill="y")
        right_frame.pack_propagate(False)

        # Título del reloj
        tk.Label(
            right_frame,
            text="🕐 Hora actual",
            font=("Segoe UI", 12, "bold"),
            bg="#f0f0f0",
            fg="#333333"
        ).pack(pady=(20, 10))

        # Reloj analógico
        self.reloj_analogico = RelojAnalogico(
            right_frame,
            width=200,
            height=200,
            bg="#f0f0f0",
            highlightthickness=0
        )
        self.reloj_analogico.pack(pady=10)

        # Reloj digital
        self.reloj_digital = tk.Label(
            right_frame,
            text="",
            font=("Segoe UI", 18, "bold"),
            bg="#282828",
            fg="#ECD925",
            padx=20,
            pady=10
        )
        self.reloj_digital.pack(pady=10)

        # Fecha
        self.fecha_label = tk.Label(
            right_frame,
            text="",
            font=("Segoe UI", 10),
            bg="#f0f0f0",
            fg="#666666"
        )
        self.fecha_label.pack(pady=5)

        # Actualizar reloj digital
        self.actualizar_reloj_digital()

        # Footer
        footer = tk.Label(
            self,
            text="© 2026 V&C - Sistema de Cruce de Datos",
            font=("Segoe UI", 8),
            bg="#f0f0f0",
            fg="#666666"
        )
        footer.pack(side="bottom", pady=10)

    def actualizar_reloj_digital(self):
        ahora = datetime.now()
        hora = ahora.strftime("%H:%M:%S")
        fecha = ahora.strftime("%d/%m/%Y")
        
        self.reloj_digital.config(text=hora)
        self.fecha_label.config(text=fecha)
        
        self.after(1000, self.actualizar_reloj_digital)

    def _crear_campo(self, parent, label_text, variable, command, row, is_save=False):
        # Frame para cada campo
        field_frame = tk.Frame(parent, bg="#f0f0f0")
        field_frame.grid(row=row, column=0, columnspan=3, sticky="ew", pady=8)

        # Label
        tk.Label(
            field_frame,
            text=label_text,
            font=("Segoe UI", 10, "bold"),
            bg="#f0f0f0",
            fg="#333333",
            anchor="w"
        ).pack(fill="x", pady=(0, 5))

        # Frame para entry y botón
        input_frame = tk.Frame(field_frame, bg="white", relief="solid", bd=1)
        input_frame.pack(fill="x")

        # Entry
        entry = tk.Entry(
            input_frame,
            textvariable=variable,
            font=("Segoe UI", 9),
            bg="white",
            fg="#333333",
            relief="flat",
            bd=0
        )
        entry.pack(side="left", fill="both", expand=True, padx=10, pady=8)

        # Botón
        btn_text = "💾 Guardar" if is_save else "📁 Buscar"
        btn = tk.Button(
            input_frame,
            text=btn_text,
            font=("Segoe UI", 9),
            bg="#d8d8d8",
            fg="#333333",
            activebackground="#4b4b4b",
            activeforeground="white",
            cursor="hand2",
            relief="flat",
            padx=15,
            pady=5,
            command=command
        )
        btn.pack(side="right", padx=5, pady=5)

        # Efecto hover en botón
        btn.bind("<Enter>", lambda e: btn.config(bg="#4b4b4b", fg="white"))
        btn.bind("<Leave>", lambda e: btn.config(bg="#d8d8d8", fg="#333333"))

    def sel_layout(self):
        path = filedialog.askopenfilename(
            title="Seleccionar archivo Layout",
            filetypes=[("Excel", "*.xlsx"), ("Todos los archivos", "*.*")]
        )
        if path:
            self.layout_path.set(path)

    def sel_plan(self):
        path = filedialog.askopenfilename(
            title="Seleccionar Plan de importación",
            filetypes=[("Excel", "*.xlsx"), ("Todos los archivos", "*.*")]
        )
        if path:
            self.plan_path.set(path)

    def sel_out(self):
        path = filedialog.asksaveasfilename(
            title="Guardar archivo de salida",
            defaultextension=".xlsx",
            initialfile="Cruce.xlsx",
            filetypes=[("Excel", "*.xlsx")]
        )
        if path:
            self.out_path.set(path)

    def ejecutar(self):
        if not self.layout_path.get() or not self.plan_path.get() or not self.out_path.get():
            messagebox.showerror(
                "Error - Campos incompletos",
                "Por favor, selecciona todos los archivos necesarios."
            )
            return

        # Deshabilitar botón durante ejecución
        self.btn_ejecutar.config(state="disabled", text="⏳ Procesando...")
        self.update()

        try:
            coincidencias = ejecutar_cruce(
                self.layout_path.get(),
                self.plan_path.get(),
                self.out_path.get()
            )

            guardar_config({
                "layout": self.layout_path.get(),
                "plan": self.plan_path.get(),
                "out": self.out_path.get()
            })

            if coincidencias == 0:
                messagebox.showwarning(
                    "Sin coincidencias",
                    "⚠️ No se encontraron coincidencias en los archivos."
                )
            else:
                messagebox.showinfo(
                    "✅ Proceso completado",
                    f"Archivo generado correctamente.\n\n📊 Coincidencias encontradas: {coincidencias}"
                )
        except Exception as e:
            messagebox.showerror(
                "Error en el proceso",
                f"❌ Ocurrió un error:\n\n{str(e)}"
            )
        finally:
            # Rehabilitar botón
            self.btn_ejecutar.config(state="normal", text="▶  INICIAR CRUCE")

# =========================

if __name__ == "__main__":
    app = App()
    app.mainloop()