class GestorMemoria:
    """
    Clase para gestionar la memoria disponible y asignada a los procesos.
    """
    def __init__(self, tamano_total):
        """
        Constructor de la clase GestorMemoria.

        Args:
            tamano_total (int): Tamaño total de la memoria en KB.
        """
        self.tamano_total = tamano_total
        self.memoria_disponible = tamano_total
        self.procesos_asignados = {}

    def asignar_memoria(self, proceso):
        """
        Asigna memoria a un proceso si hay suficiente espacio.

        Args:
            proceso (Proceso): El objeto Proceso al que se le asignará memoria.

        Returns:
            bool: True si la memoria se asignó con éxito, False en caso contrario.
        """
        if self.memoria_disponible >= proceso.memoria_requerida:
            self.memoria_disponible -= proceso.memoria_requerida
            self.procesos_asignados[proceso.id] = proceso
            print(f"Memoria asignada al proceso {proceso.nombre}. Memoria disponible: {self.memoria_disponible} KB")
            return True
        else:
            print(f"No hay suficiente memoria para el proceso {proceso.nombre}. Memoria requerida: {proceso.memoria_requerida} KB")
            return False

    def liberar_memoria(self, proceso_id):
        """
        Libera la memoria que estaba asignada a un proceso.

        Args:
            proceso_id (int): El ID del proceso cuya memoria se va a liberar.
        """
        if proceso_id in self.procesos_asignados:
            proceso = self.procesos_asignados.pop(proceso_id)
            self.memoria_disponible += proceso.memoria_requerida
            print(f"Memoria liberada del proceso {proceso.nombre}. Memoria disponible: {self.memoria_disponible} KB")
        else:
            print(f"El proceso con ID {proceso_id} no se encuentra en la memoria.")

    def __str__(self):
        """
        Método para obtener una representación en string del estado del gestor de memoria.
        """
        return f"Gestor de Memoria(Total: {self.tamano_total} KB, Disponible: {self.memoria_disponible} KB, Procesos: {len(self.procesos_asignados)})"