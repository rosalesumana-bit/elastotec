import os
import chromadb

# 1. Crea una base de datos local en tu PC
cliente_db = chromadb.PersistentClient(path="./base_kepler")
coleccion = cliente_db.get_or_create_collection(name="archivos_kpl")

# 2. Ruta a tu carpeta de KEPLER (cámbiala por la ruta real en tu red o PC)
# En lugar de C:\K95_Cliente\temp, apunta a la raíz donde están todos los .kpl:
carpeta_kpl = r"C:\K95_Cliente"  # O la ruta de red de tu servidor KEPLER


documentos = []
metadatos = []
ids = []
contador = 0

for raiz, _, archivos in os.walk(carpeta_kpl):
    for archivo in archivos:
        if archivo.lower().endswith(".kpl"):
            ruta_completa = os.path.join(raiz, archivo)
            try:
                # Los .kpl suelen usar codificación latin-1 o utf-8
                with open(ruta_completa, "r", encoding="latin-1") as f:
                    contenido = f.read()
                
                # Dividimos en bloques si el archivo es muy largo
                if len(contenido.strip()) > 20:
                    documentos.append(contenido[:8000]) 
                    metadatos.append({"archivo": archivo, "ruta": ruta_completa})
                    ids.append(f"kpl_{contador}")
                    contador += 1
            except Exception as e:
                print(f"No se pudo leer {archivo}: {e}")

# Guarda todo en lotes para que sea rápido
if documentos:
    coleccion.add(documents=documentos, metadatas=metadatos, ids=ids)
    print(f"¡Listo! Se indexaron {contador} archivos .kpl en la memoria local.")
