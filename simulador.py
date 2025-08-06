# Importamos las clases necesarias
from proceso import Proceso
from gestor_memoria import GestorMemoria

# Importamos la biblioteca Tkinter para la interfaz gráfica
import tkinter as tk
from tkinter import ttk, scrolledtext
import random

class Simulador:
    """
    Clase principal que gestiona la lógica de simulación y la interfaz gráfica.
    """
    def __init__(self, root):
        self.root = root
        self.root.title("Simulador de Gestión de Procesos en Memoria")
        self.root.geometry("800x600")

        # Inicializamos el gestor de memoria con 1GB (1024 MB)
        self.gestor = GestorMemoria(tamano_total=1024)
        
        # Inicializamos las listas de procesos y la cola de espera
        self.procesos_ejecucion = {} # Diccionario para procesos en memoria
        self.cola_espera = [] # Lista para procesos en cola

        # Configuramos la interfaz gráfica
        self._configurar_ui()
        
        # Inicializamos el ID para nuevos procesos
        self.next_pid = 1

    def _configurar_ui(self):
        """
        Configura todos los widgets de la interfaz gráfica.
        """
        # Marco para la creación de procesos
        marco_creacion = ttk.LabelFrame(self.root, text="Creación de Procesos")
        marco_creacion.pack(fill="x", padx=10, pady=5)
        
        # Entradas para los datos del nuevo proceso
        ttk.Label(marco_creacion, text="Nombre:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.nombre_entry = ttk.Entry(marco_creacion)
        self.nombre_entry.grid(row=0, column=1, padx=5, pady=2)
        
        ttk.Label(marco_creacion, text="Memoria (MB):").grid(row=1, column=0, padx=5, pady=2, sticky="w")
        self.memoria_entry = ttk.Entry(marco_creacion)
        self.memoria_entry.grid(row=1, column=1, padx=5, pady=2)
        
        ttk.Label(marco_creacion, text="Duración (s):").grid(row=2, column=0, padx=5, pady=2, sticky="w")
        self.duracion_entry = ttk.Entry(marco_creacion)
        self.duracion_entry.grid(row=2, column=1, padx=5, pady=2)
        
        boton_crear = ttk.Button(marco_creacion, text="Crear y Agregar Proceso", command=self._crear_proceso)
        boton_crear.grid(row=3, column=0, columnspan=2, pady=5)
        
        # Botón para iniciar la simulación
        self.boton_simular = ttk.Button(self.root, text="Iniciar Simulación", command=self.iniciar_simulacion)
        self.boton_simular.pack(pady=10)
        
        # Área de texto para la salida de la simulación
        self.texto_salida = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, height=15)
        self.texto_salida.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.texto_salida.insert(tk.END, "Simulador de Gestión de Procesos listo. Puedes crear procesos e iniciar la simulación.\n")

        # Variable para controlar el estado de la simulación
        self.simulacion_activa = False

    def _crear_proceso(self):
        """
        Crea un nuevo proceso con los datos de la GUI y lo agrega al sistema.
        """
        try:
            nombre = self.nombre_entry.get() if self.nombre_entry.get() else f"Proceso_{self.next_pid}"
            memoria = int(self.memoria_entry.get())
            duracion = int(self.duracion_entry.get())
            
            if memoria <= 0 or duracion <= 0:
                self._log("Error: Memoria y duración deben ser mayores que cero.")
                return

            proceso = Proceso(id=self.next_pid, nombre=nombre, memoria_requerida=memoria, duracion=duracion)
            self.next_pid += 1
            
            self._log(f"Proceso creado: {proceso}")
            self.agregar_proceso(proceso)
            
            # Limpiamos las entradas de la GUI
            self.nombre_entry.delete(0, tk.END)
            self.memoria_entry.delete(0, tk.END)
            self.duracion_entry.delete(0, tk.END)

        except ValueError:
            self._log("Error: Por favor, ingrese valores numéricos válidos para memoria y duración.")

    def agregar_proceso(self, proceso):
        """
        Intenta asignar memoria a un proceso. Si no hay, lo pone en la cola de espera.
        """
        if self.gestor.asignar_memoria(proceso):
            self.procesos_ejecucion[proceso.id] = proceso
            self._log(f"-> Proceso {proceso.nombre} (ID: {proceso.id}) asignado a la memoria.")
            self._actualizar_estado_gui()
        else:
            self.cola_espera.append(proceso)
            self._log(f"-> No hay suficiente memoria para el proceso {proceso.nombre}. Agregado a la cola de espera.")
            self._actualizar_estado_gui()

    def iniciar_simulacion(self):
        """
        Inicia el bucle de la simulación.
        """
        if not self.simulacion_activa:
            self.simulacion_activa = True
            self.boton_simular.config(text="Simulación en curso...", state="disabled")
            self._log("\n--- SIMULACIÓN INICIADA ---")
            self._bucle_simulacion()

    def _bucle_simulacion(self):
        """
        Bucle principal que avanza la simulación un segundo a la vez.
        """
        if not self.simulacion_activa:
            return

        self._avanzar_tiempo()
        self._liberar_procesos_terminados()
        self._revisar_cola_espera()
        
        # Actualizamos la GUI cada 1000 milisegundos (1 segundo)
        self.root.after(1000, self._bucle_simulacion)

    def _avanzar_tiempo(self):
        """
        Simula un tick de la CPU, decrementando la duración de los procesos.
        """
        for pid in list(self.procesos_ejecucion.keys()):
            proceso = self.procesos_ejecucion[pid]
            proceso.duracion -= 1
            self._log(f"[Tick] Proceso {proceso.nombre} (ID: {proceso.id}) | Duración restante: {proceso.duracion} s")

    def _liberar_procesos_terminados(self):
        """
        Verifica si algún proceso ha terminado y libera su memoria.
        """
        procesos_terminados = [p for p in self.procesos_ejecucion.values() if p.duracion <= 0]
        for proceso in procesos_terminados:
            self.gestor.liberar_memoria(proceso.id)
            del self.procesos_ejecucion[proceso.id]
            self._log(f"-> Proceso {proceso.nombre} (ID: {proceso.id}) ha terminado y su memoria ha sido liberada.")
            self._actualizar_estado_gui()
            
    def _revisar_cola_espera(self):
        """
        Revisa la cola de espera para ver si algún proceso puede ser asignado ahora.
        """
        if self.cola_espera:
            proceso = self.cola_espera[0]
            if self.gestor.memoria_disponible >= proceso.memoria_requerida:
                self._log(f"-> Re-intentando asignar el proceso {proceso.nombre} de la cola.")
                self.cola_espera.pop(0)
                self.agregar_proceso(proceso)

    def _actualizar_estado_gui(self):
        """
        Muestra el estado actual del sistema en la interfaz gráfica.
        """
        estado_memoria = f"\n--- ESTADO DE LA MEMORIA ---\n{self.gestor}\n"
        estado_ejecucion = "Procesos en Ejecución:\n"
        if not self.procesos_ejecucion:
            estado_ejecucion += "  (Ninguno)\n"
        else:
            for p in self.procesos_ejecucion.values():
                estado_ejecucion += f"  - {p.nombre} (ID: {p.id}) | Memoria: {p.memoria_requerida} MB | Duración: {p.duracion} s\n"
        
        estado_cola = "Cola de Espera:\n"
        if not self.cola_espera:
            estado_cola += "  (Vacía)\n"
        else:
            for p in self.cola_espera:
                estado_cola += f"  - {p.nombre} (ID: {p.id}) | Memoria: {p.memoria_requerida} MB\n"

        self._log(estado_memoria + estado_ejecucion + estado_cola)
        
    def _log(self, mensaje):
        """
        Añade un mensaje al área de texto de la interfaz gráfica.
        """
        self.texto_salida.insert(tk.END, f"{mensaje}\n")
        self.texto_salida.see(tk.END) # Auto-scroll para ver los mensajes más recientes


if __name__ == "__main__":
    ventana_principal = tk.Tk()
    app = Simulador(ventana_principal)
    ventana_principal.mainloop()