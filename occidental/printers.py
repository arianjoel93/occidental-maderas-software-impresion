import ipaddress
import socket

from occidental.raw_printing import print_raw


ETHERNET_PREFIX = 'ETHERNET:'


def ethernet_target(address, port=9100):
    """Return the persisted printer target for a raw TCP printer."""
    address = (address or '').strip()
    try:
        ipaddress.ip_address(address)
    except ValueError as error:
        raise ValueError('Escribe una dirección IP válida para la impresora.') from error
    try:
        port_value = int(str(port).strip())
    except (TypeError, ValueError) as error:
        raise ValueError('El puerto debe ser un número entre 1 y 65535.') from error
    if not 1 <= port_value <= 65535:
        raise ValueError('El puerto debe ser un número entre 1 y 65535.')
    return f'{ETHERNET_PREFIX}{address}:{port_value}'


def is_ethernet_target(name):
    return isinstance(name, str) and name.upper().startswith(ETHERNET_PREFIX)


def _ethernet_parts(target):
    if not is_ethernet_target(target):
        raise ValueError('Destino Ethernet inválido.')
    address, port = target[len(ETHERNET_PREFIX):].rsplit(':', 1)
    return address, int(port)


def test_ethernet(address, port=9100):
    """Open and close the printer's RAW TCP port to verify reachability."""
    target = ethernet_target(address, port)
    host, port_value = _ethernet_parts(target)
    try:
        with socket.create_connection((host, port_value), timeout=5):
            return target
    except OSError as error:
        raise OSError(f'No se pudo conectar con la impresora en {host}:{port_value}: {error}') from error


def list_printers():
    import win32print

    flags = win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS
    return sorted(win32print.EnumPrinters(flags, None, 4), key=lambda item: item['pPrinterName'].casefold())


def printer_port(name):
    import win32print

    handle = win32print.OpenPrinter(name)
    try:
        return win32print.GetPrinter(handle, 2).get('pPortName', '')
    finally:
        win32print.ClosePrinter(handle)


def default_printer():
    import pywintypes
    import win32print

    try:
        return win32print.GetDefaultPrinter()
    except pywintypes.error as error:
        if error.winerror in {2, 1801}:
            return None
        raise


def submit(name, payload):
    if is_ethernet_target(name):
        address, port = _ethernet_parts(name)
        try:
            with socket.create_connection((address, port), timeout=10) as connection:
                connection.sendall(payload)
                if hasattr(connection, 'shutdown'):
                    try:
                        connection.shutdown(socket.SHUT_WR)
                    except OSError:
                        pass
        except OSError as error:
            raise OSError(f'No se pudo imprimir por Ethernet en {address}:{port}: {error}') from error
        return f'{address}:{port}'
    return print_raw(name, payload, 'Occidental de Maderas & Derivados · Etiquetas')
