# Entrega Occidental de Maderas & Derivados

## Paquete de entrega

Este paquete corresponde a la versión 1.1.0 del Control de impresión de etiquetas para Occidental de Maderas & Derivados y Corporación Tectronic. Fue actualizado el 14 de diciembre de 2026.

Incluye:

- `01_instalador/`: instalador de Windows de la aplicación.
- `02_manual_usuario/`: manual para operación diaria.
- `03_manual_tecnico/`: manual de programación, arquitectura, datos, mantenimiento y recomendaciones.
- `04_alcance_y_condiciones/`: alcance y condiciones del servicio, más el acta independiente de entrega y aceptación para revisión y firma del Cliente y el Proveedor.
- `05_referencia/`: README y bases técnicas del proyecto.

## Instalación

1. Cierre cualquier instancia abierta de la aplicación.
2. Ejecute el instalador desde `01_instalador`.
3. Deje activada la creación del acceso directo si desea abrir la app desde el escritorio.
4. Abra la aplicación y revise en **Configuración** la impresora y el diseño predeterminado.
5. En **Base de datos**, importe o seleccione el catálogo autorizado.
6. Realice una impresión de prueba con una etiqueta y una copia antes de imprimir un lote.

La aplicación está preparada para Windows 10/11 de 64 bits y Windows Server 2022 con Desktop Experience. La impresora USB debe estar instalada previamente en Windows y contar con su controlador correspondiente.

El instalador de esta entrega incluye el runtime de escritorio de Flet. La aplicación no necesita descargar componentes ni validar certificados SSL durante el primer arranque, por lo que puede instalarse en un servidor Windows sin salida a Internet.

## Datos y respaldos

La base local se guarda en `%LOCALAPPDATA%\\Occidental Maderas\\etiquetas.sqlite3`. No elimine esa carpeta al actualizar. Antes de una reinstalación o cambio de equipo, respalde la base de datos y los archivos de configuración indicados en el manual técnico.

## Importante

- La distribución entregada no tiene firma digital y no incluye actualización automática dentro de la aplicación.
- Los detalles visuales, correcciones de defectos y ajustes menores que no agreguen comportamiento nuevo se atienden dentro del alcance entregado, conforme al documento de condiciones.
- Una nueva funcionalidad, integración, reporte, flujo, soporte de hardware no contemplado o cambio estructural se cotiza y autoriza por separado antes de realizarse.
- La impresión física y la lectura del QR deben validarse en el equipo y con la impresora del cliente.

## Contacto de soporte

Correo: soporte@tectronic.mx

Para reportar un problema, incluya versión, fecha y hora, pasos para reproducirlo, captura de pantalla y el texto completo del error. No envíe la base de datos si contiene información que deba mantenerse privada; solicite primero instrucciones de soporte.
