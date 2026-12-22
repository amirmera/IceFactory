"""
CONTROL DE VENTAS - FÁBRICA DE HIELO
------------------------------------
Funciones:
  - Precio del saco configurable (se puede cambiar según la temporada).
  - Registro de clientes y ventas (cuántos sacos compró cada cliente).
  - Efectivo cobrado del día como monto acumulado (sin detallar quién pagó).
  - Gastos por día (se muestra el día de la semana).
  - Resumen diario y semanal (lunes a domingo).

Los datos se guardan en el archivo "datos_hielo.json" junto a este programa.
Para ejecutar: abre el archivo en VS Code y presiona el botón "Run" (▶),
o en la terminal escribe:  python control_hielo.py
"""

import json
import os
import sys
from datetime import date, datetime, timedelta

# Si está empaquetado como .exe, los datos se guardan junto al .exe;
# si se ejecuta como script, junto al archivo .py
if getattr(sys, "frozen", False):
    CARPETA = os.path.dirname(sys.executable)
else:
    CARPETA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO = os.path.join(CARPETA, "datos_hielo.json")
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MONEDA = "$"


# ----------------------------------------------------------------------
# Almacenamiento
# ----------------------------------------------------------------------
def cargar():
    if os.path.exists(ARCHIVO):
        with open(ARCHIVO, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "precio_saco": None,  # se pide la primera vez
        "clientes": [],       # {id, nombre, telefono}
        "ventas": [],         # {fecha, cliente_id, sacos, precio, total}
        "efectivo": [],       # {fecha, monto}
        "gastos": [],         # {fecha, descripcion, monto}
    }


def guardar(datos):
    with open(ARCHIVO, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)


# ----------------------------------------------------------------------
# Utilidades de entrada
# ----------------------------------------------------------------------
def dinero(valor):
    return f"{MONEDA}{valor:,.2f}"


def pedir_numero(mensaje, minimo=0.0, entero=False, permitir_vacio=False):
    while True:
        texto = input(mensaje).strip().replace(",", ".")
        if texto == "" and permitir_vacio:
            return None
        try:
            numero = int(texto) if entero else float(texto)
            if numero < minimo:
                print(f"  ⚠ El valor debe ser al menos {minimo}.")
                continue
            return numero
        except ValueError:
            print("  ⚠ Escribe un número válido.")


def pedir_fecha(mensaje="Fecha (Enter = hoy, o DD/MM/AAAA): "):
    while True:
        texto = input(mensaje).strip()
        if texto == "":
            return date.today()
        try:
            return datetime.strptime(texto, "%d/%m/%Y").date()
        except ValueError:
            print("  ⚠ Formato inválido. Ejemplo: 25/12/2025")


def fmt_fecha(iso):
    d = date.fromisoformat(iso)
    return f"{DIAS[d.weekday()]} {d.strftime('%d/%m/%Y')}"


def pausa():
    input("\nPresiona Enter para continuar...")


# ----------------------------------------------------------------------
# Precio
# ----------------------------------------------------------------------
def asegurar_precio(datos):
    if datos["precio_saco"] is None:
        print("Aún no has definido el precio del saco.")
        cambiar_precio(datos)


def cambiar_precio(datos):
    actual = datos["precio_saco"]
    if actual is not None:
        print(f"Precio actual por saco: {dinero(actual)}")
    datos["precio_saco"] = pedir_numero("Nuevo precio por saco: ", minimo=0.01)
    guardar(datos)
    print(f"✔ Precio actualizado a {dinero(datos['precio_saco'])} por saco.")
    print("  (Las ventas ya registradas conservan el precio con el que se hicieron.)")


# ----------------------------------------------------------------------
# Clientes
# ----------------------------------------------------------------------
def nuevo_cliente(datos):
    nombre = input("Nombre del cliente: ").strip()
    if not nombre:
        print("  ⚠ El nombre no puede estar vacío.")
        return None
    telefono = input("Teléfono (opcional): ").strip()
    nuevo_id = max([c["id"] for c in datos["clientes"]], default=0) + 1
    cliente = {"id": nuevo_id, "nombre": nombre, "telefono": telefono}
    datos["clientes"].append(cliente)
    guardar(datos)
    print(f"✔ Cliente '{nombre}' registrado (N.º {nuevo_id}).")
    return cliente


def listar_clientes(datos):
    if not datos["clientes"]:
        print("No hay clientes registrados.")
        return
    print(f"\n{'N.º':<5}{'Nombre':<30}{'Teléfono':<15}{'Sacos comprados':>16}")
    print("-" * 66)
    for c in datos["clientes"]:
        total_sacos = sum(v["sacos"] for v in datos["ventas"] if v["cliente_id"] == c["id"])
        print(f"{c['id']:<5}{c['nombre']:<30}{c['telefono']:<15}{total_sacos:>16}")


def nombre_cliente(datos, cliente_id):
    for c in datos["clientes"]:
        if c["id"] == cliente_id:
            return c["nombre"]
    return "(cliente eliminado)"


def elegir_cliente(datos):
    """Permite elegir un cliente existente o crear uno nuevo."""
    if datos["clientes"]:
        listar_clientes(datos)
        print("\nEscribe el N.º del cliente, o 'n' para registrar uno nuevo.")
        while True:
            op = input("Cliente: ").strip().lower()
            if op == "n":
                return nuevo_cliente(datos)
            if op.isdigit():
                for c in datos["clientes"]:
                    if c["id"] == int(op):
                        return c
            print("  ⚠ Opción no válida.")
    else:
        print("No hay clientes todavía. Vamos a registrar uno.")
        return nuevo_cliente(datos)


# ----------------------------------------------------------------------
# Ventas, efectivo y gastos
# ----------------------------------------------------------------------
def registrar_venta(datos):
    asegurar_precio(datos)
    fecha = pedir_fecha()
    cliente = elegir_cliente(datos)
    if cliente is None:
        return
    sacos = pedir_numero("Cantidad de sacos: ", minimo=1, entero=True)
    print(f"Precio actual: {dinero(datos['precio_saco'])} por saco.")
    precio = pedir_numero("Precio para esta venta (Enter = precio actual): ",
                          minimo=0.01, permitir_vacio=True)
    if precio is None:
        precio = datos["precio_saco"]
    total = round(sacos * precio, 2)
    datos["ventas"].append({
        "fecha": fecha.isoformat(),
        "cliente_id": cliente["id"],
        "sacos": sacos,
        "precio": precio,
        "total": total,
    })
    guardar(datos)
    print(f"✔ Venta registrada: {cliente['nombre']} - {sacos} sacos x {dinero(precio)} = {dinero(total)}")


def registrar_efectivo(datos):
    fecha = pedir_fecha()
    monto = pedir_numero("Monto de efectivo cobrado a sumar: ", minimo=0.01)
    datos["efectivo"].append({"fecha": fecha.isoformat(), "monto": monto})
    guardar(datos)
    total_dia = sum(e["monto"] for e in datos["efectivo"] if e["fecha"] == fecha.isoformat())
    print(f"✔ Sumado. Efectivo acumulado de {fmt_fecha(fecha.isoformat())}: {dinero(total_dia)}")


def registrar_gasto(datos):
    fecha = pedir_fecha()
    print(f"Día: {DIAS[fecha.weekday()]}")
    descripcion = input("Descripción del gasto (ej. luz, combustible, sueldo): ").strip()
    if not descripcion:
        descripcion = "Gasto sin descripción"
    monto = pedir_numero("Monto del gasto: ", minimo=0.01)
    datos["gastos"].append({"fecha": fecha.isoformat(), "descripcion": descripcion, "monto": monto})
    guardar(datos)
    print(f"✔ Gasto registrado: {descripcion} - {dinero(monto)} ({fmt_fecha(fecha.isoformat())})")


# ----------------------------------------------------------------------
# Cálculos y resúmenes
# ----------------------------------------------------------------------
def totales_dia(datos, iso):
    ventas = [v for v in datos["ventas"] if v["fecha"] == iso]
    sacos = sum(v["sacos"] for v in ventas)
    vendido = sum(v["total"] for v in ventas)
    efectivo = sum(e["monto"] for e in datos["efectivo"] if e["fecha"] == iso)
    gastos = sum(g["monto"] for g in datos["gastos"] if g["fecha"] == iso)
    return {
        "sacos": sacos,
        "vendido": vendido,
        "efectivo": efectivo,
        "gastos": gastos,
        "ganancia": vendido - gastos,          # ventas menos gastos
        "por_cobrar": vendido - efectivo,      # lo vendido que aún no se cobró
        "efectivo_neto": efectivo - gastos,    # efectivo en mano tras gastos
    }


def resumen_dia(datos):
    fecha = pedir_fecha()
    iso = fecha.isoformat()
    print("\n" + "=" * 60)
    print(f"RESUMEN DE {fmt_fecha(iso).upper()}")
    print("=" * 60)

    ventas = [v for v in datos["ventas"] if v["fecha"] == iso]
    print("\nVentas:")
    if ventas:
        for v in ventas:
            print(f"  - {nombre_cliente(datos, v['cliente_id']):<25}"
                  f"{v['sacos']:>4} sacos x {dinero(v['precio'])} = {dinero(v['total'])}")
    else:
        print("  (sin ventas)")

    gastos = [g for g in datos["gastos"] if g["fecha"] == iso]
    print("\nGastos:")
    if gastos:
        for g in gastos:
            print(f"  - {g['descripcion']:<25}{dinero(g['monto']):>12}")
    else:
        print("  (sin gastos)")

    t = totales_dia(datos, iso)
    print("\n" + "-" * 60)
    print(f"Sacos vendidos:              {t['sacos']}")
    print(f"Total vendido:               {dinero(t['vendido'])}")
    print(f"Efectivo cobrado (acumulado):{dinero(t['efectivo']):>12}")
    print(f"Gastos del día:              {dinero(t['gastos'])}")
    print(f"GANANCIA DEL DÍA (ventas - gastos): {dinero(t['ganancia'])}")
    print(f"Efectivo en mano (cobrado - gastos): {dinero(t['efectivo_neto'])}")
    print(f"Pendiente por cobrar:        {dinero(t['por_cobrar'])}")


def resumen_semana(datos):
    print("Elige cualquier fecha de la semana que quieres revisar.")
    fecha = pedir_fecha()
    lunes = fecha - timedelta(days=fecha.weekday())

    print("\n" + "=" * 78)
    print(f"SEMANA DEL {lunes.strftime('%d/%m/%Y')} AL {(lunes + timedelta(days=6)).strftime('%d/%m/%Y')}")
    print("=" * 78)
    print(f"{'Día':<18}{'Sacos':>6}{'Vendido':>12}{'Efectivo':>12}{'Gastos':>12}{'Ganancia':>13}")
    print("-" * 78)

    acumulado = {"sacos": 0, "vendido": 0.0, "efectivo": 0.0, "gastos": 0.0, "ganancia": 0.0}
    for i in range(7):
        d = lunes + timedelta(days=i)
        t = totales_dia(datos, d.isoformat())
        etiqueta = f"{DIAS[i]} {d.strftime('%d/%m')}"
        print(f"{etiqueta:<18}{t['sacos']:>6}{dinero(t['vendido']):>12}"
              f"{dinero(t['efectivo']):>12}{dinero(t['gastos']):>12}{dinero(t['ganancia']):>13}")
        for k in acumulado:
            acumulado[k] += t[k]

    print("-" * 78)
    print(f"{'TOTAL SEMANA':<18}{acumulado['sacos']:>6}{dinero(acumulado['vendido']):>12}"
          f"{dinero(acumulado['efectivo']):>12}{dinero(acumulado['gastos']):>12}"
          f"{dinero(acumulado['ganancia']):>13}")
    print(f"\nPendiente por cobrar en la semana: {dinero(acumulado['vendido'] - acumulado['efectivo'])}")


# ----------------------------------------------------------------------
# Corrección de errores
# ----------------------------------------------------------------------
def eliminar_registro(datos):
    fecha = pedir_fecha()
    iso = fecha.isoformat()
    items = []
    for v in datos["ventas"]:
        if v["fecha"] == iso:
            items.append(("Venta", v, f"{nombre_cliente(datos, v['cliente_id'])} - "
                                      f"{v['sacos']} sacos - {dinero(v['total'])}", "ventas"))
    for e in datos["efectivo"]:
        if e["fecha"] == iso:
            items.append(("Efectivo", e, dinero(e["monto"]), "efectivo"))
    for g in datos["gastos"]:
        if g["fecha"] == iso:
            items.append(("Gasto", g, f"{g['descripcion']} - {dinero(g['monto'])}", "gastos"))

    if not items:
        print("No hay registros en esa fecha.")
        return
    print(f"\nRegistros de {fmt_fecha(iso)}:")
    for i, (tipo, _, texto, _) in enumerate(items, 1):
        print(f"  {i}. [{tipo}] {texto}")
    n = pedir_numero("N.º a eliminar (Enter = cancelar): ", minimo=1, entero=True, permitir_vacio=True)
    if n is None or n > len(items):
        print("Cancelado.")
        return
    _, registro, texto, lista = items[n - 1]
    if input(f"¿Eliminar '{texto}'? (s/n): ").strip().lower() == "s":
        datos[lista].remove(registro)
        guardar(datos)
        print("✔ Registro eliminado.")


# ----------------------------------------------------------------------
# Menú principal
# ----------------------------------------------------------------------
def menu():
    datos = cargar()
    asegurar_precio(datos)

    opciones = {
        "1": ("Registrar venta de sacos", registrar_venta),
        "2": ("Registrar efectivo cobrado del día", registrar_efectivo),
        "3": ("Registrar gasto", registrar_gasto),
        "4": ("Resumen del día", resumen_dia),
        "5": ("Resumen de la semana", resumen_semana),
        "6": ("Registrar nuevo cliente", nuevo_cliente),
        "7": ("Ver clientes", listar_clientes),
        "8": ("Cambiar precio del saco", cambiar_precio),
        "9": ("Eliminar un registro (corregir errores)", eliminar_registro),
        "0": ("Salir", None),
    }

    while True:
        print("\n" + "=" * 50)
        print("   FÁBRICA DE HIELO - CONTROL DE VENTAS")
        print(f"   Hoy: {DIAS[date.today().weekday()]} {date.today().strftime('%d/%m/%Y')}")
        print(f"   Precio actual del saco: {dinero(datos['precio_saco'])}")
        print("=" * 50)
        for clave, (texto, _) in opciones.items():
            print(f"  {clave}. {texto}")
        eleccion = input("\nElige una opción: ").strip()

        if eleccion == "0":
            print("¡Hasta luego!")
            break
        if eleccion in opciones:
            print()
            opciones[eleccion][1](datos)
            pausa()
        else:
            print("⚠ Opción no válida.")


if __name__ == "__main__":
    menu()
