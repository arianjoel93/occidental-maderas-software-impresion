# Occidental de Maderas & Derivados · Centro de etiquetas

Aplicación de escritorio para Windows con Python, Flet, SQLite e impresión RAW mediante pywin32.

## Ejecutar

Desde PowerShell, en la carpeta del proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

## Flujo de trabajo

La pantalla **Impresión** muestra una etiqueta de ejemplo cuando no hay selección. La tabla **Datos para impresión** queda vacía hasta seleccionar productos desde el catálogo o conservar una selección anterior.

La vista inicial **Impresión** muestra la etiqueta renderizada por Labelary junto con la tabla de datos que se enviará a la impresora. El menú superior permite abrir **Impresión**, **Base de datos**, **Diseños** y **Configuración**. Pasa el cursor por un icono para ver su nombre.

En **Impresión**, usa el menú ⋯ para **Seleccionar desde el catálogo**, **Imprimir manual** o **Historial de impresión**. El botón **Imprimir** prepara el lote. Si hay varios productos seleccionados, las flechas de la vista previa permiten revisar una etiqueta a la vez. El folio y la fecha de entrada se generan automáticamente; la captura manual no los solicita. La ventana manual se adapta al diseño configurado y muestra únicamente las variables que necesita esa etiqueta.

En las filas del catálogo, los iconos de lápiz y papelera permiten editar y eliminar. Para imprimir uno o más productos, marca sus casillas y pulsa **Imprimir lote**. Para borrar un lote, marca los productos, elige **Eliminar** y confirma la operación.

Usa el buscador redondeado y el icono de **Filtros** para limitar la búsqueda a una columna; **Columnas** abre la configuración de campos visibles. Estos controles y el menú ⋯ comparten una sola fila compacta y centrada para aprovechar mejor la pantalla de laptop. La cabecera y las separaciones verticales de Base de datos son compactas para que la tabla use más alto y muestre más filas; la tabla conserva 5 px de separación interna para que sus bordes sean visibles. Mientras no haya selección se muestran el buscador y sus controles; al marcar al menos un producto, ese mismo espacio cambia a la barra compacta de selección con el conteo, la acción para seleccionar todo el catálogo, los botones de impresión/eliminación y una X para borrar la selección, conservando la misma superficie visual. Si todavía no hay productos, **Importar Excel o CSV** aparece como acción principal en esa fila; después de cargar productos queda dentro del menú ⋯. **Seleccionar resultados** reemplaza la selección con todos los productos que coinciden, incluso en otras páginas. La paginación queda reducida a texto y flechas circulares.

1. En **Catálogo**, usa **Descargar plantilla** para guardar un Excel de ejemplo. Se usa la hoja activa con las columnas `SKU` o `Código`, `Nombre` y `Descripción` opcional.
2. Importa el Excel o CSV. **Agregar y actualizar** conserva los productos anteriores. **Reemplazar catálogo** conserva únicamente los SKU del archivo. La vista previa muestra los SKU nuevos, los valores que cambian y los que se retirarán según el modo elegido.
3. En **Diseños**, consulta la tabla, carga un archivo `.zpl`, `.tspl`, `.prn` o `.txt` con **Nuevo diseño**, o usa **Ver**, **Editar** y **Borrar**. Los `.prn` se interpretan como TSPL y deben contener un único comando `PRINT`. Las variables disponibles se muestran como botones copiables; **Copiar todas** coloca todos los tokens en el portapapeles.
4. En **Configuración**, las colas de Windows se cargan al entrar. Se preselecciona la impresora guardada o la predeterminada de Windows cuando aún no hay una guardada. Usa `USB` para una cola instalada en Windows, que es la opción predeterminada. Para una impresora de red selecciona `Ethernet`, captura la IP y el puerto RAW, normalmente `9100`, y pulsa **Probar conexión** antes de guardar. La aplicación envía el ZPL o TSPL directamente por TCP. Usa el icono de actualización junto al puerto si acabas de conectar otra impresora. Puedes cambiar el diseño predeterminado y el siguiente folio, incluso para volver a un número menor.
5. En **Preparar impresión**, usa la sección **Aplicar al lote** para asignar pedimento y copias a todas las filas. En **Productos** puedes ajustar cada fila y revisar los folios estimados. La impresora y el diseño se guardan en **Configuración**. El icono de vista previa cambia el producto que se muestra. Los diseños ZPL envían una sola etiqueta a Labelary para generar el PNG con los datos del producto y un folio estimado, sin reservarlo. La vista usa 8 puntos por mm (aproximadamente 203 dpi) y toma las dimensiones de `^PW` y `^LL` cuando están presentes. Si falta alguna medida, se usa 4 pulgadas de ancho o 6 de alto, respectivamente. Los diseños TSPL muestran los valores sin consultar Labelary. Si la vista previa falla, todavía puedes imprimir.

La aplicación reutiliza `%LOCALAPPDATA%\Occidental Maderas\etiquetas.sqlite3`. El reemplazo del catálogo afecta solo a productos. Las plantillas, la impresora configurada y el consecutivo se conservan. La última selección de impresión se conserva para volver a revisarla y los checkboxes de **Datos para impresión** permiten quitar productos del lote actual.

La aplicación sigue siendo de escritorio y la impresión se ejecuta en la computadora Windows donde está instalada. Para operar desde otra ubicación se puede usar una VPN privada como Tailscale junto con Escritorio remoto. La aplicación no publica una interfaz web ni expone directamente el puerto de la impresora; para una operación multiusuario desde un servidor se requiere desarrollar un servidor de trabajos y un agente local.

El catálogo de Occidental de Maderas & Derivados admite **Clase, Espesor, Ancho, Largo y Piezas**. Captura **No. Pedimento** en **Preparar impresión**, para todo el lote o por producto. La primera importación compatible instala el diseño **Occidental de Maderas & Derivados · Etiqueta con QR**. Si ya tienes un diseño predeterminado, puedes cambiarlo en **Configuración**. El repositorio contiene el código y la definición de la etiqueta. El Excel del cliente, los respaldos SQLite y los ejecutables se manejan por separado.

La vista previa indica el ancho y alto de la etiqueta en milímetros. Si el formato supera el espacio del diálogo, la imagen se reduce de manera proporcional. El tamaño físico que muestra el monitor depende de su resolución y escala.

Al detectar columnas nuevas, la importación solicita confirmación antes de incorporarlas. Por ejemplo, **Medida útil** queda disponible como `{{medida_util}}` en los diseños. Al actualizar un SKU, las columnas adicionales ausentes del archivo conservan sus valores anteriores. Un campo nuevo sin valor queda vacío. Si el diseño usa un campo vacío, la impresión pide confirmación antes de asignar los folios.

## Empaquetar para Windows

La pestaña **Ayuda** incluye guía rápida, solución de problemas, soporte de Tectronic e información de la versión. El PDF se guarda desde la app sin conexión.

```powershell
.\.venv\Scripts\python.exe -m pip install flet-cli==0.85.3
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --noconsole --icon "occidental/resources/tapatia-madererias.ico" --name OccidentalMaderas --distpath dist-flet --add-data "occidental/resources;occidental/resources" main.py
```

El empaquetado genera una carpeta `dist-flet\OccidentalMaderas` (modo carpeta) para evitar descomprimir todo el programa en cada inicio y reducir el tiempo de apertura.

El instalador de entrega usa una compilación offline que incluye el runtime de escritorio de Flet. Así, el primer arranque no depende de descargar componentes ni de la validación de certificados SSL del servidor.

Consulta las [bases del proyecto](docs/bases-del-proyecto.md) para ver el contrato de los diseños y los folios. Ejecuta `python -m unittest discover -s tests -v` para verificar el núcleo de etiquetas.

## Instalador para Windows

El instalador de Inno Setup se define en `installer/ControlImpresion.iss`. Compílalo con `ISCC.exe installer\ControlImpresion.iss` después de generar la carpeta `dist-flet\OccidentalMaderas` y preparar `dist-flet\catalogo-inicial.sqlite3` con el catálogo autorizado para la entrega. Usa una base nueva para el catálogo inicial. El instalador copia esa base solo si el perfil aún no tiene una y la conserva al desinstalar.

## Seguridad y releases

La aplicación almacena la base en `%LOCALAPPDATA%\Occidental Maderas`, activa `PRAGMA foreign_keys=ON`, aplica migraciones versionadas y crea respaldos diarios protegidos con Windows DPAPI en la carpeta `backups`. Para revisar los respaldos o restaurar uno desde una consola de Windows:

```powershell
python -m occidental.backup_cli list
python -m occidental.backup_cli backup
python -m occidental.backup_cli restore etiquetas-YYYYMMDD-HHMMSS.sqlite3.dpapi
```

Los logs estructurados se guardan en `%LOCALAPPDATA%\Occidental Maderas\logs\application.log` con rotación. Las dependencias quedan fijadas en los archivos de instalación y la pipeline ejecuta una revisión de dependencias antes de cada publicación.

La distribución es manual: se genera el EXE y el instalador localmente, sin firma digital ni actualización automática dentro de la aplicación. Para instalar una nueva versión, cierra la aplicación, ejecuta el nuevo instalador y conserva la base de datos existente.
