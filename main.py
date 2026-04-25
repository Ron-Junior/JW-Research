
import flet as ft

from config_manager import load_config, save_config


"""
Passo 1 - Assistente de Pesquisa Bíblica (UI/ Navegação) com Flet
Passo 2 - Gerenciamento de Arquivos Locais (Painel Direito)
- FilePicker com filtro para .pdf e .epub
- Lista dinâmica de arquivos com cards Material Design 3
- SnackBar para feedback visual
- Verificação de duplicatas
Arquitetura:
- main.py: Entrada do app
- ui_components.py: Components reutilizáveis
- config_manager.py: Lógica para ler/salvar config.json
"""

arquivos_carregados: list[dict] = []


def _create_bubble(text: str, is_user: bool) -> tuple:
    """Cria uma bolha de chat com texto expandível."""
    expanded = [False]
    text_widget = ft.Text(text, color=ft.Colors.ON_PRIMARY_CONTAINER if is_user else ft.Colors.ON_SECONDARY_CONTAINER, max_lines=5, overflow="ellipsis", selectable=True)
    btn_text = ft.Text("Ver tudo", color=ft.Colors.PRIMARY, size=12)
    
    def toggle_expand(e):
        expanded[0] = not expanded[0]
        if expanded[0]:
            text_widget.max_lines = None
            btn_text.value = "Ver menos"
        else:
            text_widget.max_lines = 5
            btn_text.value = "Ver tudo"
        bubble.update()
    
    btn = ft.TextButton(content=btn_text, visible=len(text) > 200, on_click=toggle_expand)
    
    bubble = ft.Container(
        content=ft.Column([text_widget, btn]),
        bgcolor=ft.Colors.PRIMARY_CONTAINER if is_user else ft.Colors.SECONDARY_CONTAINER,
        border_radius=12,
        padding=10,
        width=400,
    )
    
    if is_user:
        return ft.Row([ft.Container(width=10), bubble], alignment="end")
    else:
        return ft.Row([bubble, ft.Container(width=10)], alignment="start")


def _add_user_message(chat_list: ft.ListView, text: str) -> None:
    """Adiciona uma bolha de mensagem do usuário à lista de chat."""
    chat_list.controls.append(_create_bubble(text, is_user=True))
    chat_list.update()


def _add_assistant_message(chat_list: ft.ListView, text: str) -> None:
    """Adiciona uma bolha de mensagem do assistente (mock) à lista de chat."""
    chat_list.controls.append(_create_bubble(text, is_user=False))
    chat_list.update()


def main(page: ft.Page) -> None:
    page.title = "Assistente de Pesquisa Bíblica"
    page.window_width = 1200
    page.window_height = 800
    page.padding = 0
    page.bgcolor = ft.Colors.SURFACE
    page.theme = ft.Theme(color_scheme=ft.ColorScheme(
        primary="#aec7f9",
        on_primary="#143059",
        secondary="#bec6dc",
        on_secondary="#283142",
        surface="#121316",
        on_surface="#e3e2e6",
        primary_container="#00214a",
        secondary_container="#3e4759",
        surface_container_low="#1a1b1f",
        on_primary_container="#718ab8",
        on_secondary_container="#acb5cb"
    ))
    
    # FilePicker - adicionar ao services (Service na v0.84+)
    file_picker = ft.FilePicker()
    page.services.append(file_picker)
    page.update()

    _ = load_config()
    
    chat_list = ft.ListView(expand=True, auto_scroll=True, spacing=8)
    text_input = ft.TextField(
        hint_text="Digite sua pergunta...",
        border_radius=ft.BorderRadius.all(12),
        border_color=ft.Colors.PRIMARY,
        expand=True,
    )
    # IconButton com ícone válido; on_click será atribuído abaixo
    send_btn = ft.IconButton(icon=ft.Icons.SEND_ROUNDED, tooltip="Enviar", on_click=lambda e: None, icon_color=ft.Colors.PRIMARY)
    
    def on_send_click(e) -> None:
        text = text_input.value or ""
        if not text:
            return
        # Adiciona a mensagem do usuário
        _add_user_message(chat_list, text)
        text_input.value = ""
        page.update()
        # Mock responde rapidamente para teste de rolagem
        _add_assistant_message(chat_list, "Processando sua pesquisa no jw.org...")
        page.update()

    send_btn.on_click = on_send_click

    chat_footer = ft.Container(
        padding=ft.Padding(8, 6, 8, 6),
        bgcolor="blue_800",
        content=ft.Row(
            [
                text_input,
                send_btn,
            ],
        ),
        
        alignment=ft.Alignment.CENTER,
    )

    chat_panel = ft.Container(
        content=ft.Column([chat_list, chat_footer], expand=True),
        bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
        padding=10,
        expand=True,
    )

# Arquivo da base de dados local (direita)
    arquivo_lista_coluna = ft.Column(scroll="auto", expand=True)
    
    def atualizar_lista_arquivos() -> None:
        arquivo_lista_coluna.controls.clear()
        if not arquivos_carregados:
            arquivo_lista_coluna.controls.append(
                ft.Container(
                    content=ft.Text(
                        "Nenhum arquivo adicionado",
                        size=12,
                        color=ft.Colors.ON_SURFACE_VARIANT,
                        text_align="center",
                    ),
                    padding=ft.Padding.all(20),
                    alignment=ft.Alignment(0, 0),
                )
            )
        else:
            for arquivo in arquivos_carregados:
                ext = arquivo["nome"].split(".")[-1].lower()
                icone = ft.Icons.PICTURE_AS_PDF if ext == "pdf" else ft.Icons.BOOK
                
                card = ft.Card(
                    elevation=1,
                    bgcolor=ft.Colors.SURFACE_CONTAINER_HIGH,
                    content=ft.ListTile(
                        leading=ft.Icon(icone, color=ft.Colors.PRIMARY),
                        title=ft.Text(
                            arquivo["nome"],
                            size=13,
                            overflow="ellipsis",
                        ),
                        trailing=ft.IconButton(
                            icon=ft.Icons.CLOSE,
                            icon_color=ft.Colors.ERROR,
                            icon_size=18,
                            on_click=lambda e, arq=arquivo: _remover_arquivo(arq),
                        ),
                        dense=True,
                    ),
                )
                arquivo_lista_coluna.controls.append(card)
        arquivo_lista_coluna.update()

    def _adicionar_arquivo(nome: str, caminho_completo: str) -> None:
        for arq in arquivos_carregados:
            if arq["caminho_completo"] == caminho_completo:
                page.show_dialog(
                    ft.SnackBar(
                        content=ft.Text(f"Arquivo '{nome}' já foi adicionado."),
                        bgcolor=ft.Colors.ERROR_CONTAINER,
                    )
                )
                return
        
        ext = nome.split(".")[-1].lower()
        if ext not in ["pdf", "epub"]:
            page.show_dialog(
                ft.SnackBar(
                    content=ft.Text(f"Formato '{ext}' não suportado. Use PDF ou EPUB."),
                    bgcolor=ft.Colors.ERROR_CONTAINER,
                )
            )
            return
        
        arquivos_carregados.append({"nome": nome, "caminho_completo": caminho_completo})
        atualizar_lista_arquivos()

    def _remover_arquivo(arquivo: dict) -> None:
        arquivos_carregados.remove(arquivo)
        atualizar_lista_arquivos()

    async def _add_file_btn_click(e) -> None:
        arquivos_selecionados = await file_picker.pick_files(
            allow_multiple=True,
            allowed_extensions=["pdf", "epub"],
        )
        if arquivos_selecionados:
            for f in arquivos_selecionados:
                _adicionar_arquivo(f.name, f.path)
            page.show_dialog(
                ft.SnackBar(
                    content=ft.Text(f"{len(arquivos_selecionados)} arquivo(s) adicionado(s)."),
                    bgcolor=ft.Colors.PRIMARY_CONTAINER,
                )
            )

    add_file_btn = ft.FilledButton(
        content=ft.Text("Adicionar Arquivo"),
        icon=ft.Icons.ADD,
        on_click=_add_file_btn_click,
    )

    local_db_panel = ft.Container(
        content=ft.Column([
            ft.Text("Arquivos Locais", size=16, weight="bold"),
            add_file_btn,
            ft.Divider(),
            arquivo_lista_coluna,
        ], spacing=10),
        width=300,
        padding=10,
        bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
    )

    # Layout principal
    page.add(
        ft.Container(
            content=ft.Row([
                chat_panel,
                local_db_panel,
            ], spacing=15, expand=True),
            expand=True,
            padding=10,
        )
    )

    # Top-right configurações (engrenagem)
    def _open_settings_dialog(_e) -> None:
        # Campos de configuração
        api_key_input = ft.TextField(label="Google API Key", width=320)
        cx_input = ft.TextField(label="Google CX", width=320)
        ia_endpoint_input = ft.TextField(label="Endpoint IA", width=320)
        ia_key_input = ft.TextField(label="IA Key", width=320)
        model_input = ft.TextField(label="Modelo", width=320)

        dialog = ft.AlertDialog(
            title=ft.Text("Configurações"),
            content=ft.Column([
                api_key_input,
                cx_input,
                ia_endpoint_input,
                ia_key_input,
                model_input,
            ], width=680),
            actions=[
                ft.ElevatedButton("Salvar", on_click=lambda ev: _save_config_and_close(
                    ev, api_key_input, cx_input, ia_endpoint_input, ia_key_input, model_input, dialog
                )),
            ],
        )
        page.dialog = dialog
        dialog.open = True
        page.update()

        def _save_config_and_close(_ev, api_key_field, cx_field, ia_endpoint_field, ia_key_field, model_field, dlg) -> None:
            data = {
                "google_api_key": api_key_field.value,
                "google_cx": cx_field.value,
                "ia_endpoint": ia_endpoint_field.value,
                "ia_key": ia_key_field.value,
                "model": model_field.value,
            }
            save_config(data)
            dlg.open = False
            page.update()

    app_settings_icon = ft.IconButton(icon=ft.Icons.SETTINGS, on_click=_open_settings_dialog, tooltip="Configurações")
    page.appbar = ft.AppBar(title=ft.Text("Assistente de Pesquisa Bíblica"), bgcolor=ft.Colors.SURFACE, actions=[app_settings_icon])

    page.update()


if __name__ == "__main__":
    ft.run(main)
