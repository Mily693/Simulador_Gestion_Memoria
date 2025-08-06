class Proceso:
    """
    Clase para representar un proceso individual.
    """
    def __init__(self, id, nombre, memoria_requerida, duracion):
        """
        Constructor de la clase Proceso.

        Args:
            id (int): Identificador único del proceso.
            nombre (str): Nombre del proceso.
            memoria_requerida (int): Cantidad de memoria que el proceso necesita.
            duracion (int): Duración de la ejecución del proceso en segundos.
        """
        self.id = id
        self.nombre = nombre
        self.memoria_requerida = memoria_requerida
        self.duracion = duracion

    def __str__(self):
        """
        Método para obtener una representación en string del objeto Proceso.
        """
        return f"Proceso(ID: {self.id}, Nombre: {self.nombre}, Memoria: {self.memoria_requerida} KB, Duración: {self.duracion} s)"