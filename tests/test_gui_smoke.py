import inspect
import unittest

from occidental.flet_app import (
    LabelApp, WOODLAND_BACKGROUND_BASE64, WOODLAND_BACKGROUND_DATA_URI, main, manual_field_keys,
    startup_panel,
)


class GuiSmokeTest(unittest.TestCase):
    def test_application_entrypoint_and_navigation_are_importable(self):
        self.assertTrue(inspect.iscoroutinefunction(main))
        self.assertIn('Historial', inspect.getsource(LabelApp.navigate))

    def test_branding_replaces_old_menu_mark_and_update_button(self):
        navigation_source = inspect.getsource(LabelApp.draw_navigation)
        self.assertNotIn("title('OM'", navigation_source)
        self.assertIn("('Base de datos', ft.Icons.LAYERS_OUTLINED)", navigation_source)
        self.assertIn("tabs = {'Base de datos': 'Catálogo'}", navigation_source)
        self.assertNotIn('Buscar actualizaciones', inspect.getsource(LabelApp.help_page))

    def test_print_workspace_keeps_label_preview_and_catalog_selection(self):
        source = inspect.getsource(LabelApp.print_workspace)
        self.assertIn('preview_png', source)
        self.assertIn('Seleccionar desde el catálogo', source)
        self.assertIn('Imprimir manual', source)
        self.assertIn("content='Imprimir'", source)
        self.assertNotIn('import_button = ft.FilledButton', source)
        self.assertNotIn("'Impresora:'", source)
        self.assertNotIn("'Copias por registro:'", source)
        self.assertIn("selection_label = 'Sin selección'", source)
        self.assertIn('selection_override', source)
        self.assertIn('checkbox(value=item.sku in reference_skus', source)
        self.assertNotIn("title('Pedimento'", source)

    def test_catalog_has_global_selection_and_compact_pagination(self):
        source = inspect.getsource(LabelApp.catalog) + inspect.getsource(LabelApp.draw_products)
        self.assertIn('Seleccionar todo el catálogo', source)
        self.assertIn('toggle_all_catalog', source)
        self.assertIn('Borrar selección', source)
        self.assertIn('self.selection_bar = ft.Container', source)
        self.assertIn("self.select_all.content = (f'Todos {total_label} seleccionados'", source)
        self.assertIn('self.clear_selection_button.visible = bool(count)', source)
        self.assertIn('self.catalog_context_row.content = self.selection_actions_row if count else self.catalog_search_surface', source)
        self.assertIn("action('Eliminar'", source)
        self.assertIn('self.batch_print.visible = self.batch_delete.visible = bool(count)', source)
        self.assertIn('shape=ft.CircleBorder()', source)
        self.assertIn('Página {self.catalog_page + 1} de {page_count}', source)
        self.assertIn('border_radius=12', source)
        self.assertNotIn("title('Catálogo de productos'", source)

    def test_catalog_import_action_and_search_controls_adapt_to_catalog_state(self):
        navigation_source = inspect.getsource(LabelApp.draw_navigation)
        catalog_source = inspect.getsource(LabelApp.catalog)
        self.assertIn('if self.products:', navigation_source)
        self.assertIn("content='Importar Excel o CSV'", navigation_source)
        self.assertIn("primary=True, height=40", catalog_source)
        self.assertIn("self.search_box.bgcolor = '#00FFFFFF'", catalog_source)
        self.assertIn("'Buscar producto, SKU o descripción…', width=360", catalog_source)
        self.assertIn("self.search_box.border_radius = 22", catalog_source)
        self.assertIn('self.filter_button = ft.PopupMenuButton', catalog_source)
        self.assertIn('self.columns_button = ft.IconButton', catalog_source)
        self.assertIn('self.catalog_commands,', catalog_source)
        self.assertIn('self.catalog_search_surface = ft.Stack', catalog_source)
        self.assertIn('self.selection_actions_row = ft.Stack', catalog_source)
        self.assertIn("bgcolor='#00FFFFFF', border_radius=0", catalog_source)
        self.assertIn("self.catalog_context_row = ft.Container(self.catalog_search_surface, padding=0,", catalog_source)

    def test_catalog_layout_keeps_table_tall_and_selection_reactive(self):
        catalog_source = (inspect.getsource(LabelApp.catalog) + inspect.getsource(LabelApp.draw_products) +
                          inspect.getsource(LabelApp.size_catalog_grid))
        selection_source = inspect.getsource(LabelApp.toggle_page_selection)
        self.assertIn('available = (self.page.height or 720) - 205', catalog_source)
        self.assertIn('self.pagination,', catalog_source)
        self.assertIn('padding=5,', catalog_source)
        self.assertIn('self.refresh_catalog_view()', selection_source)
        self.assertNotIn('self.draw_navigation()', selection_source)
        self.assertNotIn('ft.Container(\n                ft.Text(f\'Página', catalog_source)

    def test_saving_settings_returns_to_print_workspace(self):
        source = inspect.getsource(LabelApp.settings)
        self.assertIn("heading='Configuración guardada'", source)
        self.assertIn("self.navigate('Impresión')", source)

    def test_client_background_is_embedded_as_base64(self):
        self.assertGreater(len(WOODLAND_BACKGROUND_BASE64), 500)
        self.assertTrue(WOODLAND_BACKGROUND_DATA_URI.startswith('data:image/jpeg;base64,'))

    def test_startup_spinner_uses_only_logo_and_loading_text(self):
        source = inspect.getsource(startup_panel)
        self.assertIn("'Cargando...'", source)
        self.assertIn("ft.ProgressRing(width=98", source)
        self.assertNotIn('APP_NAME, size=24', source)
        self.assertNotIn('shadow=ft.BoxShadow', source)

    def test_manual_form_uses_only_configured_label_variables(self):
        fields = {
            'espesor': 'Espesor', 'ancho': 'Ancho', 'largo': 'Largo',
            'piezas': 'Piezas', 'color': 'Color',
        }
        self.assertEqual(
            manual_field_keys(('folio', 'fecha_entrada', 'qr_occma'), fields),
            ['description', 'espesor', 'ancho', 'largo', 'piezas', 'pedimento'],
        )
        self.assertEqual(
            manual_field_keys(('nombre', 'color', 'folio'), fields),
            ['name', 'color'],
        )

    def test_manual_form_print_button_is_direct(self):
        source = inspect.getsource(LabelApp.manual_print)
        self.assertIn("action('Imprimir', continue_to_print", source)
        self.assertNotIn('Continuar a impresión', source)

    def test_windows_printer_and_design_editor_support_ethernet_and_prn(self):
        settings_source = inspect.getsource(LabelApp.settings)
        design_source = inspect.getsource(LabelApp.design_editor)
        prepare_source = inspect.getsource(LabelApp.prepare)
        self.assertIn("key='ETHERNET'", settings_source)
        self.assertIn('ethernet_target', settings_source)
        self.assertIn('printer_ip', settings_source)
        self.assertIn('printer_port', settings_source)
        self.assertIn("'prn'", design_source)
        self.assertIn("path.suffix.lower() in {'.tspl', '.prn'}", design_source)
        self.assertIn('copy_variable', design_source)
        self.assertIn('copy_all', design_source)
        self.assertIn('is_ethernet_target', prepare_source)

    def test_history_reprint_and_batch_preview_navigation(self):
        history_source = inspect.getsource(LabelApp.history)
        workspace_source = inspect.getsource(LabelApp.print_workspace)
        self.assertIn('width=150', history_source)
        self.assertIn('move_preview', workspace_source)
        self.assertIn("f'{preview_index + 1} / {len(preview_items)}'", workspace_source)
        self.assertIn('CHEVRON_LEFT', workspace_source)
        self.assertIn('CHEVRON_RIGHT', workspace_source)
        self.assertIn('CircleBorder()', workspace_source)
        self.assertIn('icon_color=INK', workspace_source)
