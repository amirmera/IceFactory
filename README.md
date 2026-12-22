# IceFactory: control de ventas para una fábrica de hielo

Programa de consola en Python para llevar las ventas, el efectivo cobrado y los gastos diarios de una fábrica de hielo. Desarrollado durante una pasantía en Ice Petals Icepetalsa S.A., con apoyo de IA generativa.

## Qué hace

- Registra clientes y ventas de sacos, con un precio configurable. Cada venta conserva el precio con el que se hizo.
- Acumula el efectivo cobrado y los gastos de cada día.
- Genera un resumen diario y otro semanal: sacos vendidos, ventas, efectivo, gastos, ganancia y saldo por cobrar.
- Permite eliminar registros para corregir errores.

## Cómo ejecutarlo

Requiere Python 3.7 o superior. No necesita instalar nada más.

```bash
python control_hielo.py
```

La primera vez pide el precio del saco. Los datos se guardan en `datos_hielo.json`, junto al programa; ese archivo está excluido del repositorio porque puede contener datos de clientes.

## Ejemplo del resumen semanal (datos ficticios)

```
SEMANA DEL 21/12/2026 AL 27/12/2026
==============================================================================
Día                Sacos     Vendido    Efectivo      Gastos     Ganancia
------------------------------------------------------------------------------
Lunes 21/12            0       $0.00       $0.00       $0.00        $0.00
Martes 22/12          10      $25.00      $20.00       $5.00       $20.00
...
TOTAL SEMANA          10      $25.00      $20.00       $5.00       $20.00

Pendiente por cobrar en la semana: $5.00
```
