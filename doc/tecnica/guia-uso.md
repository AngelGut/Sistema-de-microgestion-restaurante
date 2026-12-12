# Guía de uso por rol

Explica cómo usa RestoFlow cada tipo de usuario. Para instalar y abrir la aplicación, consulta la [guía de Docker](../instalacion/docker.md); con la configuración predeterminada, se abre en `http://localhost:3000`.

| Rol | Pantalla | Dispositivo sugerido | Tareas principales |
| --- | --- | --- | --- |
| Mesero | Mesas y cuentas | Tableta | Abrir cuentas, tomar pedidos, entregarlos y cobrar. |
| Cocinero | Pantalla de cocina | Pantalla en la cocina | Preparar los pedidos y marcarlos como listos. |
| Cajero | Panel de caja | Computadora | Cuadre y cierre de caja, historial de ventas. |
| Administrador | Panel de administración | Computadora | Todo lo anterior, además de menú, personal, indicadores y asistente de IA. |

## Iniciar sesión

![Pantalla de inicio de sesión](img/guia-uso/login.png)

1. Escribe tu usuario y contraseña, y pulsa **Iniciar sesión**.
2. El sistema abre automáticamente la pantalla de tu rol.
3. Para salir, usa el botón de cerrar sesión de tu pantalla. La sesión también se cierra sola después de 8 horas.

Al instalar la aplicación se crean usuarios de demostración para cada rol (`admin`, `mesero1`, `cocinero1` y `cajero`), todos con la contraseña `1234`.

## Mesero

### Ver las mesas

![Mesas y cuentas activas](img/guia-uso/mesero-mesas.png)

La pantalla principal muestra todas las mesas. Las **ocupadas** aparecen resaltadas, con el tiempo desde que se abrieron; las **libres**, en blanco. A la derecha, **Cuentas activas** lista las cuentas abiertas con su total; puedes buscarlas por nombre o número de mesa.

### Abrir una cuenta

![Cuentas de una mesa](img/guia-uso/mesero-mesa.png)

1. Toca una mesa.
2. Pulsa **Nueva cuenta** y escribe el nombre del cliente.
3. Una mesa puede tener varias cuentas a la vez; por ejemplo, una por persona.

Desde esta pantalla, **Pedir** agrega productos a una cuenta y **Cobrar** abre el cobro. El ícono de lápiz cambia el nombre de la cuenta.

### Tomar un pedido

![Menú por categorías](img/guia-uso/mesero-menu.png)

1. En la cuenta, pulsa **Pedir** o **Añadir items**.
2. Elige una categoría y pulsa **Seleccionar** en el producto.
3. En el detalle del producto, indica la cantidad, quita ingredientes (por ejemplo, "sin cebolla") y elige adicionales con costo. Pulsa **Agregar**.
4. Repite con los demás productos. El ícono del carrito muestra cuántos llevas.
5. Abre el carrito y pulsa **Enviar pedido**. Los pedidos llegan a la cocina al instante.

### Seguir los pedidos de una cuenta

![Detalle de la cuenta](img/guia-uso/mesero-cuenta.png)

Cada pedido muestra su estado: **En espera**, **En proceso**, **Entregado** o **Devuelto**. Desde aquí puedes:

- **Editar** un pedido ya enviado, por ejemplo para cambiar la cantidad.
- Marcarlo como **Entregado** al llevarlo a la mesa. Si la cocina está saturada, se puede entregar directamente sin pasar por "En proceso".
- **Cancelar** un pedido, indicando el motivo (mínimo 5 caracteres). La cancelación queda registrada en la auditoría.
- Pulsar **Devuelto** en un pedido entregado si el cliente lo reclama, indicando el motivo. Vuelve a la cocina con alta prioridad.
- Pulsar **Regresar** si un pedido se marcó como entregado por error; vuelve a En proceso.

### Cobrar

![Cobro de una cuenta](img/guia-uso/mesero-cobro.png)

1. Pulsa **Pagar cuenta** o **Cobrar**.
2. Elige el método de pago: **Efectivo**, **Tarjeta** o **Transferencia**.
3. Escribe la propina, si la hay.
4. En efectivo, escribe el monto recibido o usa los botones de montos rápidos; la calculadora muestra el cambio.
5. Pulsa **Finalizar pago**. La cuenta se cierra y, si la mesa no tiene otras cuentas, queda libre.

Una cuenta no se puede cerrar mientras tenga pedidos pendientes en la cocina.

## Cocinero

![Pantalla de cocina](img/guia-uso/cocina.png)

La pantalla de cocina muestra un ticket por pedido, en orden de llegada, con la mesa, el cliente, el tiempo de espera y las indicaciones (por ejemplo, ingredientes que se deben quitar). Se actualiza sola cuando llegan pedidos nuevos o cambian.

1. Pulsa **En proceso** al empezar a preparar un pedido.
2. Pulsa **Listo** cuando esté terminado; el pedido pasa a **Entregado** y desaparece de la pantalla.
3. Los pedidos devueltos por un mesero vuelven a aparecer marcados como **Alta prioridad**, con el motivo de la devolución.

## Cajero

![Cuadre de caja](img/guia-uso/cajero-caja.png)

El cajero entra directamente al **Cuadre de caja**. Su menú incluye Dashboard, Mesas, Caja, Historial de ventas y Ajustes.

### Cuadre y cierre de caja

1. Revisa los totales cobrados desde el último cierre, separados por **Efectivo**, **Tarjeta**, **Transferencia** y **Otros**.
2. **Total recaudado** indica cuántas cuentas se incluyen; **Propinas** muestra la parte que corresponde a los meseros, ya incluida en los totales.
3. Pulsa **Cerrar día** para registrar el cierre. Los totales vuelven a cero para el siguiente turno.
4. **Historial caja** muestra los cierres anteriores, con la fecha, el responsable y los montos.

### Historial de ventas

El cajero también puede consultar las cuentas cerradas y la auditoría de cancelaciones, igual que el administrador (ver más abajo).

## Administrador

El administrador tiene acceso a todas las secciones del panel. Además de lo descrito para el cajero, puede usar las siguientes.

### Dashboard

![Dashboard](img/guia-uso/admin-dashboard.png)

Muestra los indicadores del período elegido (**Hoy**, **Últimos 7 días** o **Este mes**): ventas y su variación respecto al período anterior, tiempo promedio de cocina, pedidos activos, tendencia de ventas, productos más vendidos y actividad reciente de las mesas.

### Menú

![Gestión del menú](img/guia-uso/admin-menu.png)

1. Busca productos por nombre o fíltralos por categoría y estado.
2. **Crear producto** agrega uno nuevo; **Editar** modifica uno existente.
3. **Desactivar** retira un producto del menú sin borrarlo, para conservar el historial de ventas. Se puede reactivar después.

![Edición de un producto](img/guia-uso/admin-editar-producto.png)

En la edición de un producto se cambian el nombre, la categoría, el precio, la descripción y la foto. También se administran:

- **Ingredientes:** opciones gratuitas que el cliente puede quitar, como "sin cebolla".
- **Adicionales:** extras con costo que se suman al precio, como "extra queso".
- **Gestionar tipos:** las categorías del menú.

### Mesas

Es la misma pantalla del mesero. El administrador puede abrir cuentas, tomar pedidos y cobrar desde el panel.

### Personal

![Gestión del personal](img/guia-uso/admin-personal.png)

1. **Crear empleado** registra un usuario con su nombre, usuario, contraseña y rol.
2. **Ver ficha** muestra y edita los datos del empleado: documento de identidad, teléfono, dirección, fecha de ingreso y foto.
3. **Desactivar** impide que el usuario inicie sesión, sin borrar su historial.

### Caja

![Cuadre de caja del administrador](img/guia-uso/admin-cuadre-caja.png)

Funciona igual que para el cajero.

### Historial de ventas

![Historial y auditoría de ventas](img/guia-uso/admin-historial-ventas.png)

Lista las cuentas cerradas con su cliente, mesa, método de pago, hora y total. Se puede buscar por cliente y filtrar por mesa, método de pago y fechas. Debajo, **Auditoría de cancelaciones** muestra los pedidos cancelados del día con su motivo, monto y responsable.

### Asistente de IA

![Asistente de IA](img/guia-uso/admin-asistente-ia.png)

Solo el administrador tiene acceso. Responde preguntas en lenguaje natural sobre los indicadores del restaurante.

1. Elige el período: **Hoy**, **Últimos 7 días** o **Este mes**.
2. Escribe la pregunta (hasta 500 caracteres), por ejemplo: "¿Cómo van las ventas hoy y qué productos se vendieron más?".
3. Pulsa **Enviar**. La respuesta aparece junto con los datos que se usaron para generarla, para poder revisarla.

El asistente es de solo lectura: no modifica pedidos, precios, usuarios ni la caja. Sus respuestas se basan únicamente en los indicadores calculados por el sistema; si un dato no está disponible, lo indica. Si el servicio de IA no está disponible, muestra un mensaje de error y el resto de la aplicación sigue funcionando. El funcionamiento técnico se describe en la [especificación técnica](especificacion-tecnica.md#asistente-de-inteligencia-artificial).
