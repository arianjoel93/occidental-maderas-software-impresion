# Manual técnico de desarrollo

## 1. Propósito

Este documento describe la solución entregada para el Control de impresión de etiquetas de Occidental de Maderas & Derivados. Está dirigido a programación, soporte técnico y mantenimiento. Explica las herramientas utilizadas, la arquitectura, la persistencia, el flujo de impresión, el empaquetado, las pruebas y las recomendaciones para futuras versiones.

## 2. Herramientas y versiones

| Componente | Uso |
| --- | --- |
| Python 3.14 | Lenguaje principal y lógica de negocio |
| Flet 0.85.3 | Interfaz gráfica de escritorio para Windows |
| SQLite 3 | Base de datos local de catálogo, diseños, configuración e historial |
| ReportLab | Generación del manual PDF |
| openpyxl y csv | Lectura de Excel y CSV |
| Labelary | Renderizado de vista previa para diseños ZPL |
| pywin32 | Detección de impresoras y envío RAW a la cola de Windows |
| PyInstaller | Empaquetado del ejecutable en modo carpeta |
| Inno Setup 6 | Creación del instalador para Windows |
| unittest | Pruebas automatizadas del núcleo y de la interfaz |
| GitHub | Control de versiones y respaldo del código |

## 3. Estructura del proyecto

- `main.py`: punto de entrada de la aplicación.
- `occidental/flet_app.py`: ventanas, navegación, catálogo, impresión, configuración e historial.
- `occidental/labels.py`: modelos, validación, diseños, folios y generación de comandos.
- `occidental/occma.py`: plantilla y reglas específicas de Occidental de Maderas & Derivados.
- `occidental/labelary.py`: solicitud y renderizado de vistas previas ZPL.
- `occidental/printers.py`: detección de colas Windows, validación de IP y puerto, prueba de conectividad y envío RAW por USB o Ethernet.
- `occidental/raw_printing.py`: envío de comandos RAW a Windows.
- `occidental/backup_cli.py`: consulta, creación y restauración de respaldos.
- `occidental/resources/`: logo, iconos, plantillas y manual integrado.
- `tests/`: pruebas automatizadas.
- `scripts/build_manual.py`: generación del manual de usuario PDF.
- `installer/ControlImpresion.iss`: definición del instalador.

El instalador entregado incluye el runtime de escritorio de Flet dentro del paquete. Esto evita que el primer arranque dependa de una descarga desde Internet y evita errores `SSL: CERTIFICATE_VERIFY_FAILED` en servidores Windows con certificados raíz o políticas de red restringidas.

## 4. Arquitectura y flujo

La aplicación es de escritorio y trabaja localmente. Flet presenta la interfaz; los módulos de dominio validan y transforman los datos; SQLite conserva la información; la capa de impresoras entrega comandos RAW a la cola de Windows o directamente a una impresora Ethernet por TCP.

El flujo normal es:

1. El usuario importa o selecciona productos en **Base de datos**.
2. La selección se conserva al regresar a **Impresión**.
3. La aplicación construye la tabla del lote y la vista previa de cada etiqueta.
4. Al imprimir, se reserva el folio, se genera la etiqueta ZPL o TSPL y se envía el trabajo a Windows.
5. El historial guarda la información necesaria para consultar o reimprimir.

La interfaz usa una actualización ligera cuando cambia un checkbox del catálogo para no reconstruir toda la navegación. El buscador, filtros, columnas y la barra de selección se mantienen en una fila transparente y centrada para la vista de laptop.

La impresión Ethernet guarda el tipo de conexión, la IP y el puerto. El valor predeterminado es USB. En Ethernet, `printers.py` abre una conexión TCP al puerto configurado, normalmente 9100, y envía el payload ZPL o TSPL sin convertirlo. La pantalla de Configuración incluye **Probar conexión** para separar errores de red de errores de la plantilla. No se debe publicar el puerto RAW de la impresora en Internet; el acceso remoto debe resolverse con una VPN privada, Escritorio remoto o un agente local de impresión.

## 5. Base de datos

La base es SQLite y se guarda por perfil de Windows en `%LOCALAPPDATA%\\Occidental Maderas\\etiquetas.sqlite3`. Su uso local evita requerir un servidor para la operación diaria.

La aplicación activa `PRAGMA foreign_keys=ON` y mantiene migraciones versionadas para que el esquema pueda evolucionar sin perder datos. Las entidades principales son:

- productos del catálogo;
- columnas y valores adicionales importados;
- diseños ZPL y TSPL;
- configuración de impresora y diseño predeterminado;
- consecutivo de folios;
- trabajos de impresión e historial;
- respaldos y metadatos de operación.

Las actualizaciones del catálogo se ejecutan en transacciones. El modo agregar y actualizar conserva registros existentes; el modo reemplazar modifica únicamente el catálogo de productos y mantiene diseños, impresora y consecutivo.

## 6. Seguridad y respaldo

La base se mantiene en una carpeta de datos del usuario, no en `Program Files`, para evitar errores de permisos. Los respaldos automáticos se protegen con Windows DPAPI cuando el entorno lo permite y se guardan en la carpeta de respaldos de la aplicación.

Operaciones disponibles desde una consola del proyecto:

```powershell
python -m occidental.backup_cli list
python -m occidental.backup_cli backup
python -m occidental.backup_cli restore etiquetas-YYYYMMDD-HHMMSS.sqlite3.dpapi
```

Recomendaciones:

- conservar una copia externa de la base y de los diseños autorizados;
- probar una restauración antes de considerar válido un respaldo;
- no enviar bases con datos sensibles por correo sin autorización;
- mantener actualizado Windows y el controlador de la impresora;
- cerrar la aplicación antes de copiar manualmente la base.

## 7. Logging y diagnóstico

Los logs estructurados se guardan en `%LOCALAPPDATA%\\Occidental Maderas\\logs\\application.log` con rotación. Si aparece un `PermissionError`, la ruta de logs debe permanecer dentro de `AppData` del usuario y no dentro de la carpeta de instalación.

Para investigar un problema se debe registrar:

- versión instalada;
- fecha y hora;
- vista y acción que produjo el problema;
- impresora seleccionada;
- mensaje completo del error;
- si el problema ocurre con un registro, lote o diseño específico.

No se deben registrar contraseñas, credenciales ni información que no sea necesaria para diagnosticar la operación.

## 8. Diseños e impresión

Los diseños aceptan variables como `{{sku}}`, `{{nombre}}`, `{{descripcion}}` y `{{folio}}`, además de las variables específicas del catálogo. El folio y la fecha de entrada son automáticos. Los diseños ZPL se previsualizan mediante Labelary; los diseños TSPL muestran los valores sin depender de Labelary.

El editor permite cargar archivos `.zpl`, `.tspl`, `.prn` y `.txt`. Un `.prn` se interpreta como TSPL y debe contener un único comando `PRINT 1`, `PRINT 1,1` o `PRINT 1, 1`. Después de cargarlo, el usuario puede editar el código desde la misma ventana y guardar el diseño. Los botones de variables copian el token completo, por ejemplo `{{sku}}`; **Copiar todas** copia el conjunto disponible en una lista separada por saltos de línea.

La etiqueta OCCMA utiliza producto, fecha de entrada, descripción, pedimento y piezas en el QR, separados por tabulaciones ASCII. El pedimento puede quedar vacío. Todas las copias del mismo producto conservan su folio.

Antes de publicar una plantilla nueva hay que comprobar:

1. que exista un único inicio y cierre del formato;
2. que el tamaño corresponda a la etiqueta física;
3. que las variables tengan valores de prueba;
4. que el QR pueda leerse con el dispositivo del cliente;
5. que la impresión sea correcta en el modelo de impresora instalado.

## 9. Pruebas y publicación

La suite se ejecuta con:

```powershell
python -B -m unittest discover -s tests -q
python -m compileall -q main.py occidental tests
```

La publicación local se realiza en este orden:

1. ejecutar pruebas y compilación;
2. revisar cambios en Git;
3. actualizar versión y documentación;
4. generar el paquete PyInstaller en modo carpeta;
5. compilar `installer/ControlImpresion.iss` con Inno Setup;
6. probar el instalador en un perfil limpio o máquina de validación;
7. abrir la aplicación, cambiar entre Base de datos e Impresión y realizar una impresión de prueba;
8. registrar el commit y la fecha de entrega.

Para probar la nueva ruta Ethernet se deben ejecutar los casos automatizados de validación de IP, puerto, conexión y envío RAW, y además comprobar con una impresora real que el puerto configurado acepta el lenguaje de la plantilla. La prueba de conectividad no sustituye la prueba física de impresión.

La entrega actual se distribuye sin firma digital y sin actualización automática. Si en el futuro se incorpora firma o actualización, debe documentarse el certificado, la custodia de claves, el canal de distribución y el procedimiento de reversión.

## 10. Mantenimiento recomendado

- Mantener un commit por cambio funcional y actualizar la documentación en la misma entrega.
- No modificar directamente la base del cliente para corregir datos; utilizar la interfaz o una migración controlada.
- No cambiar el contrato del QR sin coordinar la aplicación que lo lee.
- Probar la aplicación con la escala de Windows utilizada por el cliente, especialmente en laptop.
- Validar impresoras TSC, Zebra u otros modelos antes de comprometer una nueva plantilla.
- Conservar el instalador entregado junto con este manual técnico y el documento de alcance.

## 11. Límites conocidos

- La operación es local por perfil de Windows; la numeración no se comparte entre varias computadoras.
- La impresión física depende de la cola y el controlador instalados en Windows.
- La vista previa de ZPL requiere conectividad con Labelary cuando se solicita ese renderizado.
- La distribución actual no tiene firma digital ni actualizaciones automáticas.
