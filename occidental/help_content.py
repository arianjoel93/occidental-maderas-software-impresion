"""Release information and operator guidance."""

VERSION = '1.1.0'
PUBLISHER = 'Corporación Tectronic S.A. de C.V.'
SUPPORT_EMAIL = 'soporte@tectronic.mx'
SUPPORT_PHONE = '+52 1 33 1940 6154'
WHATSAPP_URL = 'https://wa.me/523319406154'
MANUAL_FILE = 'Manual_Usuario_Occidental_de_Maderas_Derivados.pdf'

GUIDE = (
    ('Vista inicial', (
        'La pantalla Impresión muestra una etiqueta de ejemplo cuando todavía no hay una selección. La tabla de Datos para impresión queda vacía hasta elegir productos desde Base de datos o conservar una selección anterior.',
    )),
    ('Revisar la impresión', (
        'La pantalla Impresión muestra la etiqueta renderizada por Labelary y, a la derecha, los registros seleccionados que se enviarán a imprimir.',
        'En el menú ⋯ elige Seleccionar desde el catálogo para marcar los productos. El botón Imprimir abre la preparación del lote.',
        'Si seleccionas varias etiquetas, usa las flechas anterior y siguiente de la vista previa para revisarlas una por una.',
        'La aplicación conserva la última selección utilizada para imprimir; los checkboxes de la tabla permiten quitar productos del lote actual.',
    )),
    ('Configurar el equipo', (
        'En Configuración selecciona USB para usar una cola instalada en Windows; es la conexión predeterminada. Guarda el diseño predeterminado y el siguiente folio.',
        'Para una impresora de red elige Ethernet, escribe la IP y el puerto RAW, normalmente 9100, y pulsa Probar conexión. Después guarda la configuración. La aplicación envía ZPL o TSPL directamente a esa dirección.',
        'Si Ethernet no responde, revisa la IP fija, el puerto de impresión, la red local y el firewall. No publiques el puerto de la impresora directamente en Internet.',
    )),
    ('Importar y consultar productos', (
        'En Base de datos abre ⋯ y elige Importar Excel o CSV cuando ya existan productos; si el catálogo está vacío, usa el botón verde principal. Para madera, el archivo usa Clase, Espesor, Ancho, Largo y Piezas.',
        'Revisa las altas, cambios y retiros. Agregar y actualizar conserva los demás productos. Reemplazar catálogo conserva únicamente los del archivo.',
        'Busca por clase o medida y usa Filtros para limitar el campo de búsqueda. Usa el lápiz de la fila para corregir un producto.',
        'Mientras no hay selección se muestran el buscador redondeado, los iconos Filtros y Columnas y el menú ⋯ en una sola fila. La cabecera y las separaciones verticales son compactas para mostrar más filas de productos; la tabla conserva una separación interna de 5 px. Al marcar un producto, ese mismo espacio cambia a una barra compacta con la misma superficie visual, el conteo, la acción para marcar todo el catálogo, Imprimir lote, Eliminar y una X para borrar la selección. Cuando todo está marcado, muestra el total global y conserva la X. La paginación usa texto y flechas circulares.',
    )),
    ('Preparar e imprimir', (
        'Desde Impresión pulsa Imprimir para abrir la preparación del lote. En Aplicar al lote puedes asignar un pedimento y una cantidad de copias a todas las filas.',
        'Ajusta las excepciones por fila. Las copias de un producto comparten folio y pedimento. La vista previa se puede recorrer con las flechas del encabezado.',
        'En el menú ⋯ elige Imprimir manual para capturar un producto sin guardarlo en la base. La ventana muestra solo los campos que utiliza el diseño configurado; el folio y la fecha se generan automáticamente.',
        'Pulsa Imprimir y verifica la salida física. Trabajo enviado indica que Windows recibió el trabajo.',
    )),
    ('Diseños', (
        'En Diseños puedes cargar archivos .zpl, .tspl, .prn o .txt. Los archivos .prn se interpretan como TSPL; confirma que incluyan un único comando PRINT.',
        'Después de cargar el archivo puedes editarlo desde la ventana Nuevo diseño o Editar diseño. Pulsa una variable para copiarla con el formato {{variable}} o usa Copiar todas.',
    )),
    ('Consultar y reimprimir', (
        'En Historial busca por folio, fecha de impresión, producto o Leer QR. Si el QR coincide con varias etiquetas, identifica el folio y la fecha que necesitas.',
        'Pulsa Reimprimir en la fila. Se conserva el folio y el contenido original de la etiqueta.',
    )),
)

TROUBLESHOOTING = (
    ('La impresora no aparece', 'Revisa la conexión y el controlador en Windows. Actualiza la lista en Configuración y guarda la cola correcta.'),
    ('El trabajo se envió pero no salió', 'Revisa la cola de Windows, el material y los avisos de la impresora. Comprueba si salió alguna copia antes de reenviar.'),
    ('Ethernet no imprime', 'En Configuración pulsa Probar conexión. Si falla, confirma la IP, el puerto RAW 9100, que la computadora tenga acceso a la misma red y que la impresora acepte ZPL o TSPL por TCP.'),
    ('El QR no llena el formulario', 'Coloca el cursor en Producto. El lector debe emitir Tab entre Producto, Fecha de entrada, Descripción, No. Pedimento y Piezas. Comprueba que la fecha acepte DD/MM/AAAA.'),
    ('El pedimento aparece vacío', 'Captúralo en Preparar impresión y confirma el valor de la fila antes de imprimir.'),
    ('La vista previa no carga', 'Usa Reintentar y revisa la conexión a internet. La vista previa ZPL utiliza Labelary.'),
    ('La aplicación tarda en abrir', 'La versión instalada usa una carpeta de ejecución para evitar descomprimir todo el programa en cada inicio. Si es el primer arranque después de una instalación, espera unos segundos; los siguientes arranques deben ser más rápidos.'),
    ('Necesito restaurar un respaldo', 'Cierra la app. Conserva una copia de la base actual y contacta a soporte antes de sustituirla. Confirma el siguiente folio al terminar.'),
)
