import customtkinter as ctk
from tkinter import messagebox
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

        # --- PANEL LATERAL ---
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color="#F9F9F9")
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        if self.logo_fagor:
            ctk.CTkLabel(self.sidebar, image=self.logo_fagor, text="").pack(pady=(30, 20))
        
        btn_style = {"height": 45, "width": 190, "font": ("Arial Bold", 13)}
        ctk.CTkButton(self.sidebar, text="📝 NUEVO REGISTRO", fg_color="#1C5EED", command=self.show_registration, **btn_style).pack(pady=10, padx=15)
        ctk.CTkButton(self.sidebar, text="📊 HISTORIAL", fg_color="#EE1330", command=self.show_history, **btn_style).pack(pady=10, padx=15)
        ctk.CTkButton(self.sidebar, text="📥 EXPORTAR CSV", fg_color="#26A32D", command=self.export_csv, **btn_style).pack(pady=10, padx=15)

        if self.logo_inferior:
            ctk.CTkLabel(self.sidebar, image=self.logo_inferior, text="").pack(side="bottom", pady=(50, 20), padx=20, anchor="sw")

        self.main_container = ctk.CTkFrame(self, corner_radius=0, fg_color="#F9F9F9")
        self.main_container.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        
        self.h_var = ctk.StringVar(value="1")
        self.h_var.trace_add("write", lambda *args: self.show_registration())
        
        self.show_registration()

    def clear_main_container(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()

    def get_horno_status_info(self, horno_num, max_year=None):
        """
        Escanea las carpetas de años para consolidar el histórico del horno.
        Si max_year está definido, solo toma en cuenta registros de años <= max_year.
        """
        base_dir = "logs_hornos"
        todos_registros = []
        
        if os.path.exists(base_dir):
            for carpeta in os.listdir(base_dir):
                if carpeta.isdigit():
                    anio_folder = int(carpeta)
                    if max_year is not None and anio_folder > max_year:
                        continue
                    ruta = os.path.join(base_dir, carpeta, "registros.json")
                    if os.path.exists(ruta):
                        try:
                            with open(ruta, "r", encoding='utf-8') as f:
                                for reg in json.load(f):
                                    if str(reg.get('horno')) == str(horno_num):
                                        dt = datetime.strptime(reg.get('fecha'), "%d/%m/%Y")
                                        if max_year is None or dt.year <= max_year:
                                            todos_registros.append((dt, reg))
                        except:
                            continue

        if not todos_registros:
            return {"estado": "SIN_REGISTROS", "meses": 0, "fecha_prod": None}

        todos_registros.sort(key=lambda x: x[0], reverse=True)
        ultimo_dt, ultimo_registro = todos_registros[0]
        ultimo_evento = str(ultimo_registro.get("evento", "")).upper()

        if any(f in ultimo_evento for f in ["FALLA", "REPARACION", "EMERGENCIA"]):
            return {"estado": "FALLA", "meses": 0, "fecha_prod": None}

        if "PRODUCCION" in ultimo_evento:
            ref_date = datetime.now()
            if max_year is not None:
                if max_year < ref_date.year:
                    ref_date = datetime(max_year, 12, 31)
                elif max_year > ref_date.year:
                    # Para años futuros donde no hay registros aún
                    return {"estado": "SIN_REGISTROS", "meses": 0, "fecha_prod": None}
            
            meses = (ref_date.year - ultimo_dt.year) * 12 + (ref_date.month - ultimo_dt.month)
            meses = max(1, meses)
            return {"estado": "PRODUCCION", "meses": meses, "fecha_prod": ultimo_dt.strftime("%d/%m/%Y")}

        return {"estado": "PRODUCCION", "meses": 0, "fecha_prod": None}

    def show_registration(self):
        self.clear_main_container()
        ctk.CTkLabel(self.main_container, text="REGISTRO DE HORNOS FAGOR EDERLAN", font=("Arial Black", 30)).pack(pady=(20, 10))

        content_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=20)
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_columnconfigure(1, weight=1)

        # --- IZQUIERDA: Formulario ---
        f_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        f_frame.grid(row=0, column=0, padx=20, pady=20, sticky="n")

        txt_style = {"font": ("Arial", 15, "bold"), "text_color": "#000000"}
        ctk.CTkLabel(f_frame, text="NÚMERO DE HORNO:", **txt_style).pack(pady=(10, 5), anchor="w")
        ctk.CTkOptionMenu(f_frame, values=[str(i) for i in range(1, 9)], variable=self.h_var, fg_color="#A8A8A5").pack(pady=10, fill="x")

        ctk.CTkLabel(f_frame, text="TIPO DE EVENTO:", **txt_style).pack(pady=(20, 5), anchor="w")
        self.e_var = ctk.StringVar(value="PRODUCCION")
        
        eventos_lista = [
            "PRODUCCION", 
            "FALLA", 
            "REPARACION", 
            "MANTENIMIENTO PREVENTIVO",
            "INSPECCION",
            "LIMPIEZA",
            "CALIBRACION",
            "PARO DE EMERGENCIA",
            "OTROS"
        ]
        ctk.CTkOptionMenu(f_frame, values=eventos_lista, variable=self.e_var, fg_color="#A8A5A5").pack(pady=10, fill="x")

        ctk.CTkLabel(f_frame, text="FECHA (DD/MM/YYYY):", **txt_style).pack(pady=(20, 5), anchor="w")
        self.f_entry = ctk.CTkEntry(f_frame, font=("Arial", 14))
        self.f_entry.insert(0, datetime.now().strftime("%d/%m/%Y"))
        self.f_entry.pack(pady=10, fill="x")

        ctk.CTkButton(f_frame, text="GUARDAR DATOS", height=55, font=("Arial Black", 14), fg_color="#ED1C24", command=self.save_data).pack(pady=40)

        # --- DERECHA: Estado ---
        r_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        r_frame.grid(row=0, column=1, padx=20, pady=20, sticky="n")
        if self.img_horno: ctk.CTkLabel(r_frame, image=self.img_horno, text="").pack(pady=10)

        h_actual = self.h_var.get()
        info_status = self.get_horno_status_info(h_actual)
        
        estado = info_status["estado"]
        meses = info_status["meses"]

        if estado == "FALLA":
            color_p = "#ED1C24"
            msg = "⚠️ HORNO EN FALLA / DETENIDO"
            borde_dinamico = "#ED1C24"
            progreso = 1.0
        elif estado == "PRODUCCION" and meses > 0:
            if meses >= 12:
                color_p = "#FF9800"
                msg = f"🟠 Mantenimiento Sugerido: {meses} Meses Acumulados"
                borde_dinamico = "#FF9800"
                progreso = 1.0
            else:
                color_p = "#26A32D"
                msg = f"🟢 Operación Normal: {meses} Meses"
                borde_dinamico = "#26A32D"
                progreso = min(meses / 12, 1.0)
        else:
            color_p = "#000000"
            msg = "Sin registros de producción activa"
            borde_dinamico = "#000000"
            progreso = 0

        status_box = ctk.CTkFrame(r_frame, fg_color="#EBEBEB", corner_radius=10, 
                                  border_width=4, border_color=borde_dinamico)
        status_box.pack(fill="x", pady=20, padx=10)
        
        ctk.CTkLabel(status_box, text=f"ESTADO DEL HORNO {h_actual}", font=("Arial Bold", 16)).pack(pady=5)
        
        self.prog_bar = ctk.CTkProgressBar(status_box, progress_color=color_p, height=15)
        self.prog_bar.set(progreso)
        self.prog_bar.pack(pady=10, padx=30, fill="x")
        
        ctk.CTkLabel(status_box, text=msg, font=("Arial Bold", 13), text_color=color_p).pack(pady=5)

        ctk.CTkButton(status_box, text="🔍 VER DETALLES DE VIDA ÚTIL", fg_color="#171A22", height=30,
                      command=lambda: self.show_lifecycle_details(h_actual)).pack(pady=10)

    def show_lifecycle_details(self, horno_num):
        self.clear_main_container()
        
        ctk.CTkLabel(self.main_container, text=f"DETALLES DE VIDA ÚTIL - HORNO {horno_num}", 
                     font=("Arial Black", 24), text_color="#1C5EED").pack(pady=30)

        info_card = ctk.CTkFrame(self.main_container, fg_color="white", corner_radius=15, 
                                 border_width=1, border_color="#DDDDDD")
        info_card.pack(pady=10, padx=50, fill="x")

        info = self.get_horno_status_info(horno_num)
        meses = info["meses"]
        f_inicio = info["fecha_prod"] or "Sin registros"

        if info["estado"] == "FALLA":
            estado_texto = "🔴 Detenido por Falla"
            estado_color = "#ED1C24"
        elif meses >= 12:
            estado_texto = f"🟠 Mantenimiento Sugerido ({meses} Meses)"
            estado_color = "#FF9800"
        elif meses > 0:
            estado_texto = f"🟢 Operación Normal ({meses} Meses)"
            estado_color = "#26A32D"
        else:
            estado_texto = "⚫ Sin Registros de Producción"
            estado_color = "#000000"

        grid_f = ctk.CTkFrame(info_card, fg_color="transparent")
        grid_f.pack(pady=20, padx=20, fill="x")
        
        ctk.CTkLabel(grid_f, text="Último Inicio de Producción Registrado:", font=("Arial Bold", 14), text_color="gray").grid(row=0, column=0, padx=20, pady=10, sticky="w")
        ctk.CTkLabel(grid_f, text=f_inicio, font=("Arial Bold", 16), text_color="black").grid(row=0, column=1, padx=20, pady=10, sticky="w")

        ctk.CTkLabel(grid_f, text=f"Acumulado a la Fecha ({datetime.now().strftime('%d/%m/%Y')}):", font=("Arial Bold", 14), text_color="gray").grid(row=1, column=0, padx=20, pady=10, sticky="w")
        ctk.CTkLabel(grid_f, text=f"{meses} Meses", font=("Arial Bold", 16), text_color="black").grid(row=1, column=1, padx=20, pady=10, sticky="w")

        ctk.CTkLabel(grid_f, text="Estado General de Operación:", font=("Arial Bold", 14), text_color="gray").grid(row=2, column=0, padx=20, pady=10, sticky="w")
        ctk.CTkLabel(grid_f, text=estado_texto, font=("Arial Black", 16), text_color=estado_color).grid(row=2, column=1, padx=20, pady=10, sticky="w")

        ctk.CTkButton(self.main_container, text="⬅️ VOLVER AL REGISTRO", 
                      fg_color="#4D4D4D", command=self.show_registration).pack(pady=30)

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
                with open(file_path, "r", encoding='utf-8') as r: data = json.load(r)
            
            data.append({"horno": h, "evento": e, "fecha": f, "mes": mes_es, "comentarios": "", "id": datetime.now().strftime("%Y%m%d%H%M%S%f")})
            with open(file_path, "w", encoding='utf-8') as w: json.dump(data, w, indent=4, ensure_ascii=False)
            messagebox.showinfo("FAGOR", "Datos guardados correctamente.")
            self.show_registration()
        except Exception as err:
            messagebox.showerror("Error", f"Error: {err}")

    # --- HISTORIAL BASADO EN TARJETAS SIMPLIFICADAS ---
    def show_history(self):
        self.clear_main_container()
        ctk.CTkLabel(self.main_container, text="HISTORIAL POR HORNO", font=("Arial Black", 22)).pack(pady=10)
        
        s_bar = ctk.CTkFrame(self.main_container, fg_color="#F9F9F9", corner_radius=10)
        s_bar.pack(pady=5, padx=20, fill="x")
        
        ctk.CTkLabel(s_bar, text="AÑO DE CONSULTA:", font=("Arial Bold", 13)).pack(side="left", padx=(10, 2))
        self.y_entry = ctk.CTkEntry(s_bar, placeholder_text="Año", width=100)
        self.y_entry.insert(0, str(datetime.now().year))
        self.y_entry.pack(side="left", padx=10, pady=10)
        
        ctk.CTkButton(s_bar, text="BUSCAR", width=100, fg_color="#171A22", command=self.load_history).pack(side="left", padx=10)
        
        self.history_scroll = ctk.CTkScrollableFrame(self.main_container, fg_color="#F9F9F9", corner_radius=10)
        self.history_scroll.pack(pady=10, fill="both", expand=True, padx=20)
        
        for col in range(4):
            self.history_scroll.grid_columnconfigure(col, weight=1)

        self.load_history()

    def load_history(self):
        for w in self.history_scroll.winfo_children(): 
            w.destroy()

        yr_str = self.y_entry.get().strip()
        yr = int(yr_str) if yr_str.isdigit() else datetime.now().year
        path = f"logs_hornos/{yr}/registros.json"
        
        all_data = []
        if os.path.exists(path):
            with open(path, "r", encoding='utf-8') as r:
                all_data = json.load(r)

        for h_num in range(1, 9):
            row = (h_num - 1) // 4
            col = (h_num - 1) % 4
            
            horno_records = [r for r in all_data if str(r.get("horno")) == str(h_num)]
            horno_records.sort(key=lambda x: datetime.strptime(x['fecha'], "%d/%m/%Y"), reverse=True)
            
            self.create_horno_card(self.history_scroll, h_num, horno_records, row, col, yr)

    def create_horno_card(self, parent, h_num, records, row, col, yr):
        # 1. Obtener el estado general filtrado por el año de consulta
        status_info = self.get_horno_status_info(h_num, max_year=yr)
        estado_gen = status_info["estado"]
        meses_acum = status_info["meses"]

        # 2. Definir el color y texto de la tarjeta
        if estado_gen == "FALLA":
            color_borde = "#ED1C24" # Rojo
            txt_acum = "⚠️ EN FALLA"
        elif estado_gen == "PRODUCCION" and meses_acum > 0:
            if meses_acum >= 12:
                color_borde = "#FF9800" # Naranja
                txt_acum = f"🟠 {meses_acum} Meses Acum."
            else:
                color_borde = "#26A32D" # Verde
                txt_acum = f"🟢 {meses_acum} Meses Acum."
        else:
            color_borde = "#333333" # Negro/Gris oscuro para sin registros
            txt_acum = "⚫ Sin Registros"

        # 3. Comprobar si hay comentarios u observaciones guardadas en el año seleccionado
        tiene_comentarios = any(r.get("comentarios", "").strip() != "" for r in records)

        # Crear tarjeta limpia
        card = ctk.CTkFrame(parent, fg_color="#FFFFFF", corner_radius=15, border_width=3, border_color=color_borde)
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

        # Barra superior de color dinámico
        ctk.CTkFrame(card, fg_color=color_borde, corner_radius=4, height=8).pack(fill="x", padx=8, pady=(8, 5))

        # Contenedor del título
        header_frame = ctk.CTkFrame(card, fg_color="transparent")
        header_frame.pack(pady=(5, 2))

        ctk.CTkLabel(header_frame, text=f"🔥 HORNO {h_num}", font=("Arial Black", 18), text_color="#171A22").pack(side="left")

        # Dibujo del punto azul si hay comentarios
        if tiene_comentarios:
            dot = ctk.CTkFrame(header_frame, width=12, height=12, corner_radius=6, fg_color="#1C5EED")
            dot.pack(side="left", padx=(8, 0))

        # Insignia de Meses Acumulados / Estado
        badge_status = ctk.CTkLabel(card, text=txt_acum, font=("Arial Bold", 12), 
                                    text_color="white", fg_color=color_borde, corner_radius=10, padx=10, pady=2)
        badge_status.pack(pady=(2, 8))

        # Botón para acceder al detalle de registros
        btn_abrir = ctk.CTkButton(card, text="VER REGISTROS ➡️", font=("Arial Bold", 11), fg_color="#171A22",
                                  command=lambda: self.open_horno_details_window(h_num, records, yr))
        btn_abrir.pack(pady=(5, 12), padx=15, fill="x")

    def open_horno_details_window(self, h_num, records, yr):
        win = ctk.CTkToplevel(self)
        win.title(f"HISTORIAL - HORNO {h_num} ({yr})")
        win.geometry("650x500")
        win.attributes("-topmost", True)

        ctk.CTkLabel(win, text=f"REGISTROS DEL HORNO {h_num} ({yr})", font=("Arial Black", 20), text_color="#1C5EED").pack(pady=15)

        if not records:
            ctk.CTkLabel(win, text="Este horno no tiene registros individuales ingresados durante este año.", font=("Arial", 14), text_color="gray").pack(pady=50)
            return

        scroll = ctk.CTkScrollableFrame(win, fg_color="#F4F4F4")
        scroll.pack(fill="both", expand=True, padx=15, pady=10)

        for item in records:
            r_box = ctk.CTkFrame(scroll, fg_color="#FFFFFF", corner_radius=10, border_width=1, border_color="#E0E0E0")
            r_box.pack(fill="x", pady=6, padx=5)

            head = ctk.CTkFrame(r_box, fg_color="transparent")
            head.pack(fill="x", padx=12, pady=10)

            col_ev = self.get_event_color(item.get("evento"))
            ctk.CTkLabel(head, text=item.get("evento"), font=("Arial Bold", 12), fg_color=col_ev, text_color="white", corner_radius=4, padx=8, pady=2).pack(side="left")
            ctk.CTkLabel(head, text=f"Fecha: {item.get('fecha')} ({item.get('mes')})", font=("Arial Bold", 12), text_color="#555555").pack(side="left", padx=15)

            eid = item.get("id")
            
            ctk.CTkButton(head, text="🗑️", width=35, height=30, fg_color="#ED1C24", font=("Arial Bold", 12),
                          command=lambda e=eid, y=yr, w=win: [w.destroy(), self.delete_entry(e, y)]).pack(side="right", padx=(5, 0))

            ctk.CTkButton(head, text="✏️ Ver / Editar Comentario", width=150, height=30, font=("Arial Bold", 11), fg_color="#1C5EED",
                          command=lambda e=eid, y=yr, w=win: [w.destroy(), self.open_comment_window(e, y)]).pack(side="right")

    def get_event_color(self, ev):
        ev = str(ev).upper()
        if "PRODUCCION" in ev:
            return "#26A32D"
        elif "REPARACION" in ev or "FALLA" in ev or "EMERGENCIA" in ev:
            return "#ED1C24"
        elif "MANTENIMIENTO" in ev or "INSPECCION" in ev or "CALIBRACION" in ev:
            return "#D1D417"
        elif "LIMPIEZA" in ev:
            return "#00A896"
        else:
            return "#7F8C8D"

    def open_comment_window(self, eid, yr):
        path = f"logs_hornos/{yr}/registros.json"
        if not os.path.exists(path): return
        
        with open(path, "r", encoding='utf-8') as r: data = json.load(r)
        idx = next((i for i, item in enumerate(data) if item["id"] == eid), None)
        if idx is None: return
        
        win = ctk.CTkToplevel(self)
        win.title("Ver / Editar Observaciones")
        win.geometry("600x400")
        win.attributes("-topmost", True)
        
        ctk.CTkLabel(win, text="Observaciones del Registro:", font=("Arial Black", 14)).pack(pady=(15, 5))
        
        txt = ctk.CTkTextbox(win, width=550, height=230, font=("Arial", 12))
        txt.pack(pady=10)
        txt.insert("0.0", data[idx].get("comentarios", ""))
        
        def save_comment():
            data[idx]["comentarios"] = txt.get("0.0", "end-1c")
            with open(path, "w", encoding='utf-8') as w: json.dump(data, w, indent=4, ensure_ascii=False)
            win.destroy()
            self.load_history()

        ctk.CTkButton(win, text="GUARDAR CAMBIOS", fg_color="#26A32D", font=("Arial Black", 13), command=save_comment).pack(pady=10)

    def delete_entry(self, eid, yr):
        if messagebox.askyesno("Eliminar", "¿Estás seguro de borrar este registro?"):
            path = f"logs_hornos/{yr}/registros.json"
            if os.path.exists(path):
                with open(path, "r", encoding='utf-8') as r: data = json.load(r)
                data = [i for i in data if i["id"] != eid]
                with open(path, "w", encoding='utf-8') as w: json.dump(data, w, indent=4, ensure_ascii=False)
                self.load_history()
                self.show_registration()

    def export_csv(self):
        try:
            yr = self.y_entry.get() if hasattr(self, 'y_entry') else str(datetime.now().year)
            path = f"logs_hornos/{yr}/registros.json"
            if os.path.exists(path):
                with open(path, "r", encoding='utf-8') as f: data = json.load(f)
                out = f"Reporte_Hindenlang_{yr}.csv"
                with open(out, "w", newline="", encoding="utf-8-sig") as f:
                    w = csv.DictWriter(f, fieldnames=["horno", "evento", "fecha", "mes", "comentarios"], extrasaction="ignore")
                    w.writeheader()
                    w.writerows(data)
                messagebox.showinfo("CSV", f"Generado: {out}")
            else:
                messagebox.showwarning("CSV", f"No existen registros para exportar en el año {yr}.")
        except Exception as e: 
            messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    app = FagorHindenlangApp()
    app.mainloop()