from __future__ import annotations

import json
import random
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Generic, Protocol, TypeVar

ARCHIVO_PARTIDA = Path("partida_aurora.json")

# INTERFAZ: define qué debe ofrecer un objeto que pueda guardarse

class Guardable(Protocol):
    def guardar(self) -> None:
        ...

# EXCEPCIONES PERSONALIZADAS

class EnergiaAgotadaError(Exception):
    """Se produce cuando el explorador no tiene energía suficiente."""

class RespuestaInvalidaError(Exception):
    """Se produce cuando una respuesta no tiene el formato esperado."""

# GENERICIDAD: caja que puede almacenar cualquier tipo de objeto

T = TypeVar("T")

class Caja(Generic[T]):
    def __init__(self) -> None:
        self._elementos: list[T] = []

    def agregar(self, elemento: T) -> None:
        self._elementos.append(elemento)

    def obtener_todos(self) -> list[T]:
        return self._elementos.copy()

    def cantidad(self) -> int:
        return len(self._elementos)
    
# COMPOSICIÓN: el explorador contiene su inventario

class Inventario:
    def __init__(self) -> None:
        self.objetos: Caja[str] = Caja()

    def agregar(self, objeto: str) -> None:
        self.objetos.agregar(objeto)

    def mostrar(self) -> None:
        elementos = self.objetos.obtener_todos()
        if not elementos:
            print("  Tu inventario está vacío.")
            return

        for numero, objeto in enumerate(elementos, start=1):
            print(f"  {numero}. {objeto}")

class Explorador:
    def __init__(self, nombre: str, energia: int = 100,
                 puntos: int = 0, sala_actual: int = 0) -> None:
        self.nombre = nombre
        self.energia = energia
        self.puntos = puntos
        self.sala_actual = sala_actual
        self.inventario = Inventario()

    def gastar_energia(self, cantidad: int) -> None:
        if self.energia < cantidad:
            raise EnergiaAgotadaError("No tienes energía suficiente.")
        self.energia -= cantidad

    def recuperar_energia(self, cantidad: int) -> None:
        self.energia = min(100, self.energia + cantidad)

    def mostrar_estado(self) -> None:
        print("\n" + "─" * 48)
        print(f" EXPLORADOR: {self.nombre}")
        print(f" Energía: {self.energia}/100")
        print(f" Puntos:  {self.puntos}")
        print(f" Sala:    {self.sala_actual + 1}/5")
        print("─" * 48)

# CLASE ABSTRACTA: todos los desafíos deben implementar resolver

class Desafio(ABC):
    def __init__(self, titulo: str, descripcion: str,
                 recompensa: int = 20) -> None:
        self.titulo = titulo
        self.descripcion = descripcion
        self.recompensa = recompensa
        self.resuelto = False

    @abstractmethod
    def resolver(self) -> bool:
        pass

# HERENCIA Y POLIMORFISMO: tres tipos de desafíos diferentes

class DesafioLogica(Desafio):
    def __init__(self) -> None:
        super().__init__(
            "El código de los científicos",
            "Completa la secuencia: 2, 4, 8, 16, ¿qué número sigue?"
        )

    def resolver(self) -> bool:
        print("\n🧩 DESAFÍO DE LÓGICA")
        print(self.descripcion)
        respuesta = input("Tu respuesta: ").strip()
        return respuesta == "32"

class DesafioCalculo(Desafio):
    def __init__(self) -> None:
        super().__init__(
            "El reactor matemático",
            "El reactor tiene 5 módulos. Cada uno produce 12 unidades. "
            "¿Cuántas unidades producen en total?"
        )

    def resolver(self) -> bool:
        print("\n🔢 DESAFÍO DE CÁLCULO")
        print(self.descripcion)
        respuesta = input("Tu respuesta: ").strip()
        return respuesta == "60"

class DesafioCiencia(Desafio):
    def __init__(self) -> None:
        super().__init__(
            "El laboratorio de energía",
            "¿Qué planeta del sistema solar es conocido como el planeta rojo?"
        )

    def resolver(self) -> bool:
        print("\n🔬 DESAFÍO DE CIENCIA")
        print(self.descripcion)
        respuesta = input("Tu respuesta: ").strip().lower()
        return respuesta in ("marte", "el planeta marte")

class DesafioMemoria(Desafio):
    def __init__(self) -> None:
        super().__init__(
            "La memoria artificial",
            "Recuerda el código que aparecerá en pantalla."
        )

    def resolver(self) -> bool:
        codigo = str(random.randint(100, 999))
        print("\n🧠 DESAFÍO DE MEMORIA")
        print("Memoriza este código:")
        print(f"\n             {codigo}\n")
        input("Presiona ENTER cuando estés listo...")
        print("\n" * 35)
        respuesta = input("Escribe el código que recuerdas: ").strip()
        return respuesta == codigo

# AGREGACIÓN: una sala recibe un desafío creado externamente

class Sala:
    def __init__(self, nombre: str, descripcion: str,
                 desafio: Desafio) -> None:
        self.nombre = nombre
        self.descripcion = descripcion
        self.desafio = desafio

# PERSISTENCIA: implementación de la interfaz Guardable

class GestorPartida:
    def __init__(self, explorador: Explorador) -> None:
        self.explorador = explorador

    def guardar(self) -> None:
        datos = {
            "nombre": self.explorador.nombre,
            "energia": self.explorador.energia,
            "puntos": self.explorador.puntos,
            "sala_actual": self.explorador.sala_actual,
            "inventario": self.explorador.inventario.objetos.obtener_todos()
        }

        try:
            ARCHIVO_PARTIDA.write_text(
                json.dumps(datos, indent=4, ensure_ascii=False),
                encoding="utf-8"
            )
            print("\n💾 Partida guardada correctamente.")
        except OSError as error:
            print(f"\nNo se pudo guardar la partida: {error}")

    @staticmethod
    def cargar() -> Explorador | None:
        if not ARCHIVO_PARTIDA.exists():
            return None

        try:
            datos = json.loads(ARCHIVO_PARTIDA.read_text(encoding="utf-8"))

            explorador = Explorador(
                nombre=str(datos["nombre"]),
                energia=max(0, min(100, int(datos["energia"]))),
                puntos=max(0, int(datos["puntos"])),
                sala_actual=max(0, min(5, int(datos["sala_actual"])))
            )

            for objeto in datos.get("inventario", []):
                explorador.inventario.agregar(str(objeto))

            return explorador

        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError):
            print("\nLa partida guardada está dañada o no se puede leer.")
            return None

# ASOCIACIÓN: la estación trabaja con un explorador y sus salas

class EstacionAurora:
    def __init__(self, explorador: Explorador) -> None:
        self.explorador = explorador

        # Los desafíos se crean fuera de las salas y se les asignan.
        desafios: list[Desafio] = [
            DesafioLogica(),
            DesafioCalculo(),
            DesafioCiencia(),
            DesafioMemoria(),
            DesafioLogica()
        ]

        nombres = [
            ("Entrada principal", "Las luces de emergencia todavía funcionan."),
            ("Laboratorio central", "Hay pantallas con cálculos incompletos."),
            ("Sala de investigación", "Los científicos dejaron información útil."),
            ("Núcleo de memoria", "Una inteligencia artificial protege el acceso."),
            ("Cámara del reactor", "El núcleo de energía está esperando ser activado.")
        ]

        self.salas = [
            Sala(nombre, descripcion, desafio)
            for (nombre, descripcion), desafio in zip(nombres, desafios)
        ]

        # Recuperar el avance de una partida guardada.
        for indice in range(min(explorador.sala_actual, len(self.salas))):
            self.salas[indice].desafio.resuelto = True

    def mostrar_sala(self) -> None:
        sala = self.salas[self.explorador.sala_actual]
        print("\n" + "═" * 52)
        print(f"          🚀 {sala.nombre.upper()}")
        print("═" * 52)
        print(sala.descripcion)
        print(f"\nDesafío: {sala.desafio.titulo}")
        estado = "COMPLETADO" if sala.desafio.resuelto else "PENDIENTE"
        print(f"Estado: {estado}")

    def intentar_desafio(self) -> None:
        sala = self.salas[self.explorador.sala_actual]
        desafio = sala.desafio

        if desafio.resuelto:
            print("\nEste desafío ya fue completado.")
            return

        try:
            self.explorador.gastar_energia(10)
        except EnergiaAgotadaError as error:
            print(f"\n⚠️ {error}")
            print("Busca una estación de recarga en el menú.")
            return

        # POLIMORFISMO: se llama al mismo método resolver(),
        # pero cada clase ejecuta su propio desafío.
        if desafio.resolver():
            desafio.resuelto = True
            self.explorador.puntos += desafio.recompensa
            self.explorador.inventario.agregar(
                f"Fragmento de energía {self.explorador.sala_actual + 1}"
            )

            print("\n✨ ¡DESAFÍO SUPERADO!")
            print(f"+{desafio.recompensa} puntos")
            print("+1 fragmento de energía")
            self.explorador.recuperar_energia(5)

            if self.explorador.sala_actual < len(self.salas) - 1:
                self.explorador.sala_actual += 1
                print("\n🚪 ¡La siguiente puerta se ha desbloqueado!")
            else:
                self.explorador.sala_actual = len(self.salas)
                self.finalizar_juego()
        else:
            print("\n❌ Respuesta incorrecta.")
            print("Puedes volver a intentarlo.")
            print("Has gastado 10 unidades de energía.")

    def recargar(self) -> None:
        if self.explorador.energia >= 100:
            print("\nTu energía ya está al máximo.")
            return

        self.explorador.recuperar_energia(25)
        print("\n⚡ Estación de recarga activada: +25 de energía.")

    def finalizar_juego(self) -> None:
        print("\n" + "🌟" * 25)
        print("       ¡MISIÓN AURORA COMPLETADA!")
        print("🌟" * 25)
        print("\nHas restaurado el reactor de la estación.")
        print(f"Explorador: {self.explorador.nombre}")
        print(f"Puntuación final: {self.explorador.puntos}")
        print(f"Fragmentos obtenidos: {self.explorador.inventario.objetos.cantidad()}")
        print("\n¡La humanidad vuelve a tener energía!")
        print("Gracias por jugar PROYECTO AURORA.")

    def ejecutar(self) -> None:
        while self.explorador.sala_actual < len(self.salas):
            self.explorador.mostrar_estado()
            self.mostrar_sala()

            print("\n MENÚ DE OPERACIONES")
            print(" 1. Investigar / resolver desafío")
            print(" 2. Ver inventario")
            print(" 3. Recargar energía")
            print(" 4. Guardar partida")
            print(" 5. Salir del juego")

            opcion = input("\nSelecciona una opción: ").strip()

            try:
                if opcion == "1":
                    self.intentar_desafio()
                elif opcion == "2":
                    print("\n🎒 INVENTARIO")
                    self.explorador.inventario.mostrar()
                elif opcion == "3":
                    self.recargar()
                elif opcion == "4":
                    GestorPartida(self.explorador).guardar()
                elif opcion == "5":
                    GestorPartida(self.explorador).guardar()
                    print("\nMisión pausada. ¡Hasta la próxima!")
                    break
                else:
                    raise RespuestaInvalidaError(
                        "Selecciona una opción del 1 al 5."
                    )
            except RespuestaInvalidaError as error:
                print(f"\n⚠️ {error}")

            if self.explorador.sala_actual >= len(self.salas):
                break

# PROGRAMA PRINCIPAL

def iniciar() -> None:
    print("       🚀 PROYECTO AURORA")
    print("       EL MISTERIO DE LA ESTACIÓN PERDIDA")
    print("\nLa estación Aurora ha perdido su energía.")
    print("Tu misión es superar cinco desafíos y restaurar el reactor.")

    while True:
        print("\n1. Nueva partida")
        print("2. Continuar partida guardada")
        print("3. Salir")

        opcion = input("\nElige: ").strip()

        if opcion == "1":
            nombre = input("\nNombre de tu explorador: ").strip()
            if not nombre:
                nombre = "Explorador Aurora"
            explorador = Explorador(nombre)
            break

        elif opcion == "2":
            explorador = GestorPartida.cargar()
            if explorador is not None:
                print(f"\n¡Bienvenido de nuevo, {explorador.nombre}!")
                break
            print("\nNo se encontró una partida válida.")

        elif opcion == "3":
            print("\nGracias por visitar la estación Aurora.")
            return

        else:
            print("\nOpción no válida. Intenta nuevamente.")

    estacion = EstacionAurora(explorador)
    estacion.ejecutar()


if __name__ == "__main__":
    try:
        iniciar()
    except KeyboardInterrupt:
        print("\n\nJuego interrumpido. ¡Hasta pronto!")