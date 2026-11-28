# Usage

## Configurar el ciclo de facturación

En el contrato, pestaña **Ciclo de facturación**:

- **Día de facturación**: día del mes en que se emite la factura pospaga.
  Por defecto, 1. Si el mes no tiene ese día, se usa el último día del mes.
- **Duración de la prueba**: duración de la prueba gratuita desde la fecha de
  inicio del servicio. 0 = sin prueba.
- **Unidad de la prueba**: días o meses.
- **Descuento de prueba (%)**: porcentaje del descuento. Normalmente 100.
- **Omitir facturas en cero**: si se marca, no se crea la factura cuando el
  total es cero. Las fechas del contrato avanzan igualmente.

Los mismos campos están disponibles en la plantilla del contrato y se copian
al crear un contrato desde la plantilla.

## Ejemplo: inicio el 15 de octubre, facturar el 1

Contrato mensual pospago, día de facturación 1:

```text
Primer período:  15 oct – 31 oct
Primera factura: 1 nov
Importe:         precio mensual × 17/31
Siguiente:       1 nov – 30 nov, factura 1 dic
```

El precio se prorratea y la cantidad permanece en 1.

## Ejemplo: prueba de un mes desde el inicio del servicio

Contrato mensual pospago, inicio 15 de octubre, día 1, prueba de **1 mes**:

```text
Prueba: 15 oct – 14 nov

Factura 1 nov: 15 oct – 31 oct → 100% descuento
Factura 1 dic: 1 nov – 30 nov   → 14 días gratis, 16 días cobrados
Factura 1 ene: 1 dic – 31 dic   → cobro completo
```

La prueba se cuenta desde el **inicio del servicio**, no desde el primer
período completo. Si cae en el pasado, se aplica igual sobre las facturas que
cubran ese rango; no se desplaza al futuro.

La segunda factura se prorratea porque la prueba cubre solo una parte del
período:

```text
Descuento: 100% × 14/30 = 46.67%
Cobro:     100% × 16/30 = 53.33%
```

## Ejemplo: prueba de 30 días

```text
Prueba: 15 oct – 13 nov

Factura 1 nov: 15 oct – 31 oct → 100% descuento
Factura 1 dic: 1 nov – 30 nov   → 13 días gratis, 17 días cobrados
```

## Otras recurrencias

El ciclo de facturación funciona con recurrencias mensuales, trimestrales,
semestrales y anuales, y con intervalos distintos de 1.

Ejemplos con día de facturación 1:

```text
Trimestral, inicio 15 oct:
  Factura 1 nov: 15 oct – 31 oct (período parcial)
  Factura 1 feb: 1 nov – 31 ene (trimestre completo)

Anual, inicio 15 oct:
  Factura 1 nov: 15 oct – 31 oct (período parcial)
  Factura 1 nov del año siguiente: 1 nov – 31 oct (año completo)

Mensual cada 12 meses, inicio 15 oct:
  Igual que el ejemplo anual.
```

Si el contrato inicia **exactamente en el día de facturación**, el primer
período es completo según la regla. Por ejemplo, anual con inicio 1 nov:

```text
Factura 1 nov del año siguiente: 1 nov – 31 oct (año completo)
```

La prueba gratuita también se puede expresar en meses o días para estas
recurrencias:

```text
Anual + prueba de 12 meses  → primer año cubierto por la prueba
Trimestral + prueba de 3 meses → primer trimestre cubierto
```

## Recurrencia por línea y cantidad

En la tabla de líneas el sistema muestra una etiqueta combinada, por ejemplo:

```text
Cada 12 meses · Pospago
```

Ese es el intervalo real de la línea. No confundirlo con:

- **Cantidad:** unidades que se facturan en cada factura. Una línea con
  cantidad 1 e intervalo 12 factura una unidad cada 12 meses.
- **Recurrencia de la cabecera:** si **Recurrencia por línea** está marcado,
  la cabecera no actualiza las líneas existentes. Si la cabecera y las líneas
  tienen recurrencias distintas, el contrato muestra una advertencia.
  Edite la recurrencia en cada línea o desmarque **Recurrencia por línea**
  para que las líneas hereden la cabecera.
- **Total mensual recurrente (`monthly_recurring`):** es el equivalente
  mensual del precio, no el importe de la factura.
- **Unidad de medida (`uom_id`):** es la unidad del **producto** (Unidades,
  Horas, kg, etc.). No es la recurrencia. Si el producto tiene una unidad
  llamada **Mes(es)**, la columna seguirá mostrando **Mes(es)** aunque la
  línea se facture cada año. Para que esa columna diga **Año(s)**, cambie la
  unidad de medida del producto; si solo quiere ver la frecuencia de
  facturación, use la etiqueta **Cada 1 año · Pospago**.

Si el precio es mensual pero se factura cada 12 meses, use cantidad 12 o un
precio unitario igual al precio mensual × 12. El intervalo no multiplica
automáticamente la cantidad ni el precio.

Cuando **Recurrencia por línea** está desmarcado, las líneas nuevas heredan
la recurrencia, el intervalo y el tipo de facturación de la cabecera también
cuando se crean por importación, plantilla o código. Si la línea trae esos
valores explícitos, se respetan; la cabecera los actualizará cuando cambie.

## Ocultar columnas de la tabla de líneas

La tabla de líneas del contrato y la plantilla usan las **columnas opcionales
nativas de Odoo**. En la cabecera de la tabla, abre el menú de tres puntos y
elige **Columnas** para marcar o desmarcar las columnas.

La preferencia es **por usuario**: cada usuario puede ocultar las columnas que
no necesita sin afectar a los demás.

Columnas visibles por defecto:

- Producto
- Descripción
- Cantidad
- Precio unitario
- Descuento
- Subtotal
- Recurrencia (etiqueta combinada)
- Fecha de inicio (solo en la lista con recurrencia por línea)
- Próxima factura (solo en la lista con recurrencia por línea)

En la lista que hereda la recurrencia de la cabecera, las fechas de inicio y
próxima factura se controlan desde la cabecera y no se muestran en la tabla.

Columnas ocultas por defecto, que se pueden activar cuando hagan falta:

- Unidad de medida
- Distribución analítica
- Tipo de cantidad y fórmula de cantidad
- Precio automático
- Número de descuentos
- Fecha de fin
- Última fecha facturada
- Recurrente mensual
- Cliente en la lista de reportes

La columna **Producto** se mantiene siempre visible porque identifica la línea.
La columna **Descripción** se puede ocultar, pero se muestra por defecto.

## Recalcular fechas

La acción **Recalcular fechas** de la línea respeta el día de facturación
configurado. Si no hay facturas, calcula la próxima fecha desde el inicio del
contrato; si hay facturas, calcula el siguiente día de facturación después del
último período facturado.

## Facturas en cero

- **Omitir facturas en cero desmarcado** (por defecto): la factura con importe
  cero se crea.
- **Omitir facturas en cero marcado**: la factura no se crea; las fechas del
  contrato avanzan. Si la prueba continúa en el siguiente período, esa factura
  conserva el descuento prorrateado que le corresponda.

## Límites

- El ciclo de facturación y la prueba gratuita aplican a líneas **pospago**
  con recurrencia por línea.
- Recurrencias soportadas: mensual, trimestral, semestral y anual, con
  cualquier intervalo positivo.
- Para líneas prepago se mantiene el comportamiento estándar del contrato.
- No se aplica el ancla de facturación a recurrencias diarias, semanales ni
  al último día del mes; esas líneas mantienen el comportamiento estándar.
- La prueba no se extiende automáticamente al pausar el contrato.
