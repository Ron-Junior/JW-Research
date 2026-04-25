import flet as ft


def chat_row(text: str, is_user: bool) -> ft.Row:
    """Retorna uma linha de chat (bolha) alinhada à esquerda (assistente) ou à direita (usuário).

    Params:
    - text: conteúdo da mensagem
    - is_user: se True, a bolha é do usuário; senão, é do assistente
    """
    bubble = ft.Container(
        content=ft.Text(text, color="white" if is_user else "black"),
        padding=ft.Padding(10, 8, 12, 8),
        bgcolor="blue_800" if is_user else "white",
        border_radius=ft.border_radius.all(12),
        alignment=ft.Alignment.center,
    )
    # Alinhar à esquerda ou direita usando um Row com Spacer
    if is_user:
        return ft.Row([ft.Spacer(), bubble], alignment=ft.MainAxisAlignment.START)
    else:
        return ft.Row([bubble, ft.Spacer()], alignment=ft.MainAxisAlignment.START)
