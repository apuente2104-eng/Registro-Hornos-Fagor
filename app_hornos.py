import customtkinter as ctk
from tkinter import messagebox, simpledialog
from datetime import datetime
import json
import os
import csv
from PIL import Image

# Configuración de apariencia
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# Diccionario para traducir meses
MESES_ES = {
    "January": "Enero", "February": "Febrero", "March": "Marzo", 
    "April": "Abril", "May": "Mayo", "June": "Junio",
    "July": "Julio", "August": "Agosto", "September": "Septiembre",
    "October": "Octubre", "November": "Noviembre", "December": "Diciembre"
}

class FagorHindenlangApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("FAGOR EDERLAN - REGISTRO DE HORNOS")
        self.geometry("1250x850")
        self.configure(fg_color="#FFFFFF") 

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- CARGA DE RECURSOS ---
        self.img_horno = None
        self.logo_fagor = None
        self.logo_inferior = None

        try:
            if os.path.exists("horno hindelnag.JPG"):
                horno_raw = Image.open("horno hindelnag.JPG")
                self.img_horno = ctk.CTkImage(light_image=horno_raw, size=(450, 350))
            
            if os.path.exists("fagor_logo.png"):
                logo_raw = Image.open("fagor_logo.png")
                self.logo_fagor = ctk.CTkImage(light_image=logo_raw, size=(180, 45))
            
            if os.path.exists("Logo-Fagor.jpg"):
                img_inf_raw = Image.open("Logo-Fagor.jpg")
                self.logo_inferior = ctk.CTkImage(light_image=img_inf_raw, size=(180, 60))
                
        except Exception as e:
            print(f"Error recursos: {e}")

        # --- PANEL LATERAL (Sidebar) ---
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color="#F9F9F9")
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        if self.logo_fagor:
            ctk.CTkLabel(self.sidebar, image=self.logo_fagor, text="").pack(pady=(30, 20))
        
        btn_style = {"height": 45, "width": 190, "font": ("Arial Bold", 13)}
        
        ctk.CTkButton(self.sidebar, text="📝 NUEVO REGISTRO", 
                      fg_color="#1C5EED", hover_color="#3E1BD6", 
                      command=self.show_registration, **btn_style).pack(pady=10, padx=15)
        
        ctk.CTkButton(self.sidebar, text="📊 HISTORIAL", 
                      fg_color="#EE1330", hover_color="#B84141", 
                      command=self.show_history, **btn_style).pack(pady=10, padx=15)
        
        ctk.CTkButton(self.sidebar, text="📥 EXPORTAR CSV", 
                      fg_color="#26A32D", hover_color="#1B5E20", 
                      command=self.export_csv, **btn_style).pack(pady=10, padx=15)

        if self.logo_inferior:
            lbl_inf = ctk.CTkLabel(self.sidebar, image=self.logo_inferior, text="")
            lbl_inf.pack(side="bottom", pady=(50, 20), padx=20, anchor="sw")

        self.main_container = ctk.CTkFrame(self, corner_radius=0, fg_color="#F9F9F9")
        self.main_container.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        
        self.show_registration()

    def clear_main_container(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()

    def show_registration(self):
        self.clear_main_container()
        
        ctk.CTkLabel(self.main_container, 
                     text="REGISTRO DE HORNOS FAGOR EDERLAN", 
                     font=("Arial Black", 30), 
                     text_color="black").pack(pady=(20, 10))

        content_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=20)
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_columnconfigure(1, weight=1)

        f_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        f_frame.grid(row=0, column=0, padx=20, pady=20, sticky="n")

        txt_style = {"font": ("Arial", 15, "bold"), "text_color": "#333333"}

        ctk.CTkLabel(f_frame, text="NÚMERO DE HORNO:", **txt_style).pack(pady=(10, 5), anchor="w")
        self.h_var = ctk.StringVar(value="1")
        ctk.CTkOptionMenu(f_frame, values=[str(i) for i in range(1, 9)], variable=self.h_var, fg_color="#4D4D4D", button_color="#4D4D4D").pack(pady=10, fill="x")

        ctk.CTkLabel(f_frame, text="TIPO DE EVENTO:", **txt_style).pack(pady=(20, 5), anchor="w")
        self.e_var = ctk.StringVar(value="PRODUCCION")
        ctk.CTkOptionMenu(f_frame, values=["FALLA", "REPARACION", "PRODUCCION", "OTROS"], variable=self.e_var, fg_color="#4D4D4D", button_color="#4D4D4D").pack(pady=10, fill="x")

        ctk.CTkLabel(f_frame, text="FECHA (DD/MM/YYYY):", **txt_style).pack(pady=(20, 5), anchor="w")
        self.f_entry = ctk.CTkEntry(f_frame, font=("Arial", 14))
        self.f_entry.insert(0, datetime.now().strftime("%d/%m/%Y"))
        self.f_entry.pack(pady=10, fill="x")

        ctk.CTkButton(f_frame, text="GUARDAR DATOS", height=55, font=("Arial Black", 14), 
                      fg_color="#ED1C24", hover_color="#A51419", command=self.save_data).pack(pady=40)

        if self.img_horno:
            ctk.CTkLabel(content_frame, image=self.img_horno, text="").grid(row=0, column=1, padx=20, pady=20)

    def save_data(self):
        h, e, f = self.h_var.get(), self.e_var.get(), self.f_entry.get()
        try:
            dt = datetime.strptime(f, "%d/%m/%Y")
            mes_es = MESES_ES.get(dt.strftime("%B"), dt.strftime("%B"))
            path = f"logs_hornos/{dt.year}"
            if not os.path.exists(path): os.makedirs(path)
            
            file_path = f"{path}/registros.json"
            data = []
            if os.path.exists(file_path):
                with open(file_path, "r") as r: data = json.load(r)
            
            data.append({
                "horno": h, "evento": e, "fecha": f, "mes": mes_es, "comentarios": "",
                "id": datetime.now().strftime("%Y%m%d%H%M%S%f")
            })
            with open(file_path, "w") as w: json.dump(data, w, indent=4)
            messagebox.showinfo("FAGOR", "Datos guardados correctamente.")
        except Exception:
            messagebox.showerror("Error", "Formato de fecha inválido.")

    def show_history(self):
        self.clear_main_container()
        ctk.CTkLabel(self.main_container, text="HISTORIAL DE REGISTROS", font=("Arial Black", 22), text_color="#333333").pack(pady=10)

        search_bar = ctk.CTkFrame(self.main_container, fg_color="transparent")
        search_bar.pack(pady=10)
        
        self.y_entry = ctk.CTkEntry(search_bar, placeholder_text="Año")
        self.y_entry.insert(0, str(datetime.now().year))
        self.y_entry.pack(side="left", padx=10)
        ctk.CTkButton(search_bar, text="BUSCAR", width=100, fg_color="#4D4D4D", command=self.load_history).pack(side="left")

        self.history_scroll = ctk.CTkScrollableFrame(self.main_container, width=1000, height=500, fg_color="#F9F9F9")
        self.history_scroll.pack(pady=10, padx=20, fill="both", expand=True)
        
        self.load_history()

    def get_event_color(self, event_text):
        """Devuelve el color de fondo para la visualización del evento"""
        event_text = event_text.upper()
        if "PRODUCCION" in event_text:
            return "#26A32D" # Verde
        elif "REPARACION" in event_text:
            return "#D1D417" # Amarillo/Dorado
        elif "FALLA" in event_text:
            return "#ED1C24" # Rojo
        elif "OTROS" in event_text:
            return "#607D8B" # Gris Azulado
        else:
            return "#333333"

    def load_history(self):
        for widget in self.history_scroll.winfo_children():
            widget.destroy()

        y = self.y_entry.get()
        file_path = f"logs_hornos/{y}/registros.json"
        
        headers = ["MES", "HORNO", "EVENTO", "FECHA", "OBSERVACIONES", "ACCIONES"]
        for i, h in enumerate(headers):
            ctk.CTkLabel(self.history_scroll, text=h, font=("Arial Bold", 13), text_color="gray").grid(row=0, column=i, padx=15, pady=10, sticky="w")

        if os.path.exists(file_path):
            with open(file_path, "r") as r:
                data = json.load(r)
                for index, d in enumerate(data):
                    mes_display = MESES_ES.get(d.get('mes', ''), d.get('mes', ''))
                    comentario_resumen = (d.get('comentarios', '')[:15] + '..') if d.get('comentarios') else "Vacío"
                    
                    # Obtener color de fondo para el evento
                    bg_color_evento = self.get_event_color(d['evento'])
                    
                    ctk.CTkLabel(self.history_scroll, text=mes_display).grid(row=index+1, column=0, padx=15, pady=5, sticky="w")
                    ctk.CTkLabel(self.history_scroll, text=f"Horno {d['horno']}").grid(row=index+1, column=1, padx=15, pady=5, sticky="w")
                    
                    # --- DISEÑO TIPO BOTÓN PARA LA COLUMNA EVENTO ---
                    event_badge = ctk.CTkLabel(
                        self.history_scroll, 
                        text=d['evento'],
                        text_color="white",       # Letras blancas
                        fg_color=bg_color_evento,  # Fondo dinámico
                        corner_radius=6,           # Bordes redondeados
                        width=100,                 # Ancho fijo para uniformidad
                        height=24,
                        font=("Arial Bold", 11)
                    )
                    event_badge.grid(row=index+1, column=2, padx=15, pady=5)
                    
                    ctk.CTkLabel(self.history_scroll, text=d['fecha']).grid(row=index+1, column=3, padx=15, pady=5, sticky="w")
                    ctk.CTkLabel(self.history_scroll, text=comentario_resumen, text_color="#407CC2").grid(row=index+1, column=4, padx=15, pady=5, sticky="w")
                    
                    btn_frame = ctk.CTkFrame(self.history_scroll, fg_color="transparent")
                    btn_frame.grid(row=index+1, column=5, padx=15, pady=5)

                    ctk.CTkButton(btn_frame, text="Ver/Editar", width=75, height=28, fg_color="#407CC2", 
                                  command=lambda idx=index: self.open_comment_window(idx, y)).pack(side="left", padx=2)
                    
                    ctk.CTkButton(btn_frame, text="Borrar", width=75, height=28, fg_color="#ED1C24", hover_color="#A51419",
                                  command=lambda idx=index: self.delete_entry(idx, y)).pack(side="left", padx=2)
        else:
            ctk.CTkLabel(self.history_scroll, text="Sin registros.").grid(row=1, column=0, columnspan=6, pady=20)

    def open_comment_window(self, index, year):
        file_path = f"logs_hornos/{year}/registros.json"
        with open(file_path, "r") as r: data = json.load(r)
        registro = data[index]

        win = ctk.CTkToplevel(self)
        win.title(f"Detalles - Horno {registro['horno']}")
        win.geometry("820x550") 
        win.attributes("-topmost", True)

        ctk.CTkLabel(win, text="LISTADO MATERIAL DE REPARACION:", font=("Arial Bold", 14)).pack(pady=15)
        txt_area = ctk.CTkTextbox(win, width=760, height=380, font=("Arial", 12))
        txt_area.pack(pady=10, padx=20)
        txt_area.insert("0.0", registro.get("comentarios", ""))

        def save_comment():
            data[index]["comentarios"] = txt_area.get("0.0", "end-1c")
            with open(file_path, "w") as w: json.dump(data, w, indent=4)
            win.destroy()
            self.load_history()
            messagebox.showinfo("FAGOR", "Información actualizada.")

        ctk.CTkButton(win, text="GUARDAR CAMBIOS", fg_color="#26A32D", command=save_comment).pack(pady=15)

    def delete_entry(self, index, year):
        if messagebox.askyesno("Confirmar", "¿Eliminar este registro?"):
            file_path = f"logs_hornos/{year}/registros.json"
            with open(file_path, "r") as r: data = json.load(r)
            data.pop(index)
            with open(file_path, "w") as w: json.dump(data, w, indent=4)
            self.load_history()

    def export_csv(self):
        try:
            year = self.y_entry.get() if hasattr(self, 'y_entry') else str(datetime.now().year)
            json_f = f"logs_hornos/{year}/registros.json"
            if os.path.exists(json_f):
                with open(json_f, "r") as f: data = json.load(f)
                out_name = f"Reporte_Hindenlang_{year}.csv"
                with open(out_name, "w", newline="", encoding="utf-8-sig") as f:
                    writer = csv.DictWriter(f, fieldnames=["horno", "evento", "fecha", "mes", "comentarios"], extrasaction="ignore")
                    writer.writeheader()
                    writer.writerows(data)
                messagebox.showinfo("Exportación", f"Reporte generado: {out_name}")
                os.startfile(os.path.dirname(os.path.abspath(out_name)))
            else:
                messagebox.showwarning("Aviso", "No hay datos para este año.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar: {e}")

if __name__ == "__main__":
    app = FagorHindenlangApp()
    app.mainloop()