# Alcance entregado y condiciones de servicio

## 1. Identificación

**Proyecto:** Control de impresión de etiquetas para Occidental de Maderas & Derivados  
**Cliente:** Occidental de Maderas & Derivados  
**Proveedor:** Corporación Tectronic  
**Versión entregada:** 1.1.0  
**Fecha:** 9 de diciembre de 2026

Este documento describe qué se entrega, qué se considera corrección o detalle del alcance y qué se considera una nueva funcionalidad con cotización adicional. Su objetivo es evitar interpretaciones distintas después de la entrega.

## 2. Componentes incluidos

La entrega comprende:

- aplicación de escritorio para Windows;
- instalación mediante instalador de Windows;
- catálogo o base de datos local de productos;
- importación de Excel y CSV;
- selección de productos para impresión;
- preparación de datos, folio, fecha y pedimento;
- vista previa de etiquetas;
- impresión manual y por lote;
- diseños de etiqueta configurables;
- historial y reimpresión;
- configuración de una impresora USB instalada como cola de Windows y validación de disponibilidad;
- carga y edición de diseños ZPL, TSPL y PRN, con variables copiables;
- manual de usuario;
- manual técnico de programación y operación;
- documentación de instalación y respaldo.

## 3. Detalles y correcciones incluidos sin costo adicional

Se consideran parte del alcance entregado y no generan un costo adicional, siempre que no cambien el comportamiento funcional acordado:

- corrección de errores reproducibles en las funciones entregadas;
- ajustes menores de textos, alineación, espacios, colores, tamaños y distribución visual;
- corrección de desbordamientos o problemas de visualización en las resoluciones objetivo;
- ajustes menores de ayuda, manuales y mensajes para que correspondan con la versión entregada;
- corrección de instalación o configuración cuando el problema sea causado por el paquete entregado;
- ajustes necesarios para que una función ya acordada se comporte como fue especificada;
- soporte razonable para validar la operación en el entorno de Windows e impresora previamente considerado.

Estos ajustes no incluyen una nueva pantalla, nuevo flujo de negocio, nueva integración, nuevo reporte ni cambio sustancial de arquitectura.

## 4. Cambios que requieren cotización adicional

Se consideran funcionalidades o ampliaciones nuevas y requieren análisis, estimación y autorización previa por escrito:

- módulos, pantallas o procesos que no estén descritos en el alcance;
- integración con ERP, API, nube, servidor, facturación, lectores o sistemas externos;
- operación multiusuario, multi-sucursal o sincronización entre computadoras;
- nuevos tipos de etiquetas, protocolos, impresoras o hardware no considerado;
- cambios al contrato del QR o compatibilidad con otra aplicación lectora;
- reportes, exportaciones, indicadores, dashboards o automatizaciones nuevas;
- actualización automática, firma digital, distribución en la nube o portal de descargas;
- rediseño integral de la aplicación o cambio de tecnología;
- migración, limpieza o reconstrucción de datos fuera de los procesos existentes;
- cambios que impliquen nuevas reglas de negocio, permisos, usuarios o controles administrativos;
- soporte presencial, capacitación adicional o acompañamiento fuera de lo acordado;
- cualquier solicitud que requiera más horas de análisis, desarrollo, pruebas o despliegue que un ajuste menor.

## 5. Proceso para solicitar una nueva funcionalidad

1. El cliente describe la necesidad y el resultado esperado.
2. El proveedor revisa el impacto técnico, datos, interfaz, pruebas y despliegue.
3. El proveedor entrega una cotización o estimación de tiempo y costo.
4. El cliente aprueba por escrito el alcance y el costo.
5. El desarrollo se realiza en una versión identificable y se entrega para validación.
6. La documentación y el manual se actualizan cuando el cambio queda aceptado.

No se inicia una funcionalidad nueva únicamente por una conversación informal o una solicitud ambigua.

## 6. Aceptación y validación

La aceptación de la entrega considera:

- instalación correcta en un equipo compatible;
- apertura de la aplicación;
- navegación entre Base de datos e Impresión;
- selección de productos;
- vista previa de una etiqueta;
- impresión de prueba en la impresora disponible;
- consulta de historial;
- lectura de los manuales entregados.

La impresión física y la lectura del QR deben confirmarse con el equipo, consumibles, controlador y aplicación lectora del cliente. Diferencias causadas por un entorno distinto deben analizarse antes de clasificarse como defecto del software.

## 7. Datos, respaldos y responsabilidad operativa

La aplicación trabaja con una base SQLite local. El cliente debe conservar respaldos y comunicar cualquier cambio de equipo, perfil de Windows, impresora o diseño. La eliminación de la base local sin respaldo puede provocar pérdida de catálogo, configuración e historial.

La aplicación se entrega sin firma digital y sin actualización automática. Las futuras versiones se distribuyen mediante un nuevo instalador, conservando la base existente cuando el proceso de instalación lo permita.

## 8. Firmas de conformidad

Con la firma, las partes manifiestan que revisaron el alcance anterior y entienden la diferencia entre un detalle o corrección del alcance y una nueva funcionalidad con costo adicional.

### Por el cliente

Nombre: ________________________________________________

Cargo: __________________________________________________

Firma: __________________________________________________

Fecha: __________________________________________________

### Por el proveedor

Nombre: ________________________________________________

Cargo: __________________________________________________

Firma: __________________________________________________

Fecha: __________________________________________________

Este documento es una descripción operativa y comercial del alcance. Las partes pueden complementarlo con un contrato formal, condiciones fiscales, garantía, niveles de servicio y datos de contacto legalmente aplicables.
