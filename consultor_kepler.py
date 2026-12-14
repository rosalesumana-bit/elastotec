import os
import sys
import threading
import tkinter as tk
from tkinter import scrolledtext
import chromadb
from google import genai

# 1. Detecta automáticamente la carpeta exacta donde esté el .exe
if getattr(sys, 'frozen', False):
    ruta_base = os.path.dirname(sys.executable)
else:
    ruta_base = os.path.dirname(os.path.abspath(__file__))

# 2. Lee la API Key desde api_key.txt ubicado junto al .exe
archivo_key = os.path.join(ruta_base, "api_key.txt")
if os.path.exists(archivo_key):
    with open(archivo_key, "r", encoding="utf-8") as f:
        API_KEY = f.read().strip()
else:
    API_KEY = ""

client = genai.Client(api_key=API_KEY)

# 3. Conecta con la memoria local (base_kepler ubicada junto al .exe)
ruta_db = os.path.join(ruta_base, "base_kepler")
chroma_client = chromadb.PersistentClient(path=ruta_db)
coleccion = chroma_client.get_collection(name="archivos_kpl")

def mostrar_respuesta(texto_respuesta):
    chat.config(state=tk.NORMAL)
    chat.delete("end-2l", "end-1l")
    chat.insert(tk.END, f"Consultor KEPLER:\n{texto_respuesta}\n{'-'*50}\n", "ia")
    chat.see(tk.END)
    chat.config(state=tk.DISABLED)
    btn_enviar.config(state=tk.NORMAL)

def procesar_en_segundo_plano(pregunta):
    try:
        # Buscar los 10 fragmentos más relevantes
        resultados = coleccion.query(query_texts=[pregunta], n_results=10)
        
        contexto = ""
        if resultados["documents"] and resultados["documents"][0]:
            for doc, meta in zip(resultados["documents"][0], resultados["metadatas"][0]):
                archivo = meta.get("archivo", "desconocido")
                contexto += f"\n--- Archivo: {archivo} ---\n{doc}\n"

        prompt = f"""Eres un experto consultor funcional del sistema ERP KEPLER 9.5 en México.
Analiza los siguientes fragmentos de código de pantallas (.kpl) extraídos del sistema del usuario y responde su pregunta de forma clara, práctica y paso a paso (indicando nombres de campos, pestañas, menús o reglas que veas en el código).
Si la información exacta no aparece en los fragmentos, indícalo con honestidad.

PREGUNTA DEL USUARIO: {pregunta}

CÓDIGO .KPL ENCONTRADO:
{contexto}
"""

        modelos = ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite", "gemini-3.5-pro"]
        texto_respuesta = ""

        for modelo in modelos:
            try:
                respuesta = client.models.generate_content(
                    model=modelo,
                    contents=prompt
                )
                texto_respuesta = respuesta.text
                break
            except Exception as e:
                texto_respuesta = f"Error con {modelo}: {e}"
                
    except Exception as e:
        texto_respuesta = f"Error interno al buscar en la base de datos: {e}"

    ventana.after(0, mostrar_respuesta, texto_respuesta)

def consultar_ia(event=None):
    pregunta = entrada.get().strip()
    if not pregunta:
        return
    
    btn_enviar.config(state=tk.DISABLED)
    chat.config(state=tk.NORMAL)
    chat.insert(tk.END, f"\nTú: {pregunta}\n", "usuario")
    chat.insert(tk.END, "Analizando pantallas de KEPLER...\n", "sistema")
    chat.see(tk.END)
    chat.config(state=tk.DISABLED)
    entrada.delete(0, tk.END)

    # Ejecuta la búsqueda en segundo plano sin congelar la ventana
    hilo = threading.Thread(target=procesar_en_segundo_plano, args=(pregunta,), daemon=True)
    hilo.start()

# --- INTERFAZ GRÁFICA ---
ventana = tk.Tk()
ventana.title("Consultor IA - KEPLER 9.5 (Elastotec)")
ventana.geometry("650x500")
ventana.configure(bg="#1e1e1e")
ventana.attributes("-topmost", True)

chat = scrolledtext.ScrolledText(ventana, wrap=tk.WORD, bg="#252526", fg="#ffffff", font=("Consolas", 10), state=tk.DISABLED)
chat.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
chat.tag_config("usuario", foreground="#4fc1ff", font=("Consolas", 10, "bold"))
chat.tag_config("ia", foreground="#d4d4d4")
chat.tag_config("sistema", foreground="#888888", font=("Consolas", 10, "italic"))

frame_inferior = tk.Frame(ventana, bg="#1e1e1e")
frame_inferior.pack(padx=10, pady=(0, 10), fill=tk.X)

entrada = tk.Entry(frame_inferior, bg="#3c3c3c", fg="#ffffff", font=("Segoe UI", 11), insertbackground="white")
entrada.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6)
entrada.bind("<Return>", consultar_ia)

btn_enviar = tk.Button(frame_inferior, text="Preguntar", command=consultar_ia, bg="#0e639c", fg="white", font=("Segoe UI", 10, "bold"), padx=15)
btn_enviar.pack(side=tk.RIGHT, padx=(8, 0), ipady=4)

ventana.mainloop()
