from nicegui import ui


def page_frame(title: str):
    ui.label(title).classes("text-2xl font-bold mb-4")
