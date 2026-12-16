"""Nexotool UI para Python (CustomTkinter / tkinter).

Mesma identidade dos aplicativos Nexotool em C#: cabeçalho azul-marinho com linha em
degradê, cartões brancos com borda, botão principal azul, rótulos de 150 px.

Uso:
    import customtkinter as ctk
    from nexotool_theme import T, apply_theme, header, footer, card, primary_button

    app = ctk.CTk()
    apply_theme(app, dark=False)
    header(app, "DWG Cleaner", "Limpeza de arquivos DWG corrompidos")
    ...
"""
from __future__ import annotations

from dataclasses import dataclass

try:
    import customtkinter as ctk
except ImportError:  # o módulo continua útil só pelos tokens
    ctk = None


@dataclass(frozen=True)
class Palette:
    bg: str
    surface: str
    surface_alt: str
    border: str
    border_strong: str
    border_hover: str
    text: str
    text_muted: str
    text_subtle: str
    disabled: str
    disabled_fill: str
    blue: str
    blue_soft: str
    blue_selection: str
    success: str
    success_soft: str
    success_text: str
    warning: str
    warning_soft: str
    warning_text: str
    danger: str
    danger_hover: str
    danger_soft: str
    danger_text: str


# Marca (iguais nos dois temas)
NAVY = "#0B1733"
NAVY_2 = "#132447"
NAVY_3 = "#1E3260"
BLUE_HOVER = "#1D4ED8"
CYAN = "#22D3EE"
ON_NAVY = "#F8FAFC"
ON_NAVY_MUTED = "#94A3B8"
LOG_TEXT = "#E2E8F0"

LIGHT = Palette(
    bg="#F4F6FA", surface="#FFFFFF", surface_alt="#F8FAFC", border="#E2E8F0",
    border_strong="#CBD5E1", border_hover="#94A3B8", text="#0F172A", text_muted="#475569",
    text_subtle="#64748B", disabled="#94A3B8", disabled_fill="#E2E8F0", blue="#2563EB",
    blue_soft="#EFF6FF", blue_selection="#DBEAFE", success="#16A34A", success_soft="#DCFCE7",
    success_text="#166534", warning="#D97706", warning_soft="#FEF3C7", warning_text="#92400E",
    danger="#DC2626", danger_hover="#B91C1C", danger_soft="#FEE2E2", danger_text="#991B1B",
)
DARK = Palette(
    bg="#0A1222", surface="#111B2E", surface_alt="#16223A", border="#24324E",
    border_strong="#33456A", border_hover="#4E6390", text="#E6ECF5", text_muted="#A9B5C9",
    text_subtle="#8090A8", disabled="#5D6B84", disabled_fill="#1C2840", blue="#3B82F6",
    blue_soft="#14294F", blue_selection="#1D3B72", success="#22C55E", success_soft="#0F3324",
    success_text="#86EFAC", warning="#FBBF24", warning_soft="#3A2A0B", warning_text="#FCD34D",
    danger="#F87171", danger_hover="#EF4444", danger_soft="#3F1619", danger_text="#FCA5A5",
)

# Tipografia (tamanhos em pontos do Tk ≈ px do WPF)
FONT = "Segoe UI"
MONO = "Cascadia Mono"
FS = {
    "page_title": 22, "lock_title": 18, "window_title": 17, "dialog_title": 16,
    "subtitle": 13, "body": 13, "table": 12, "small": 12, "hint": 11, "section": 10,
}

# Medidas
RADIUS_CONTROL = 8
RADIUS_CARD = 12
CONTROL_HEIGHT = 36
BUTTON_MIN_WIDTH = 120
LABEL_WIDTH = 150
PAGE_PAD = (28, 22)  # x, y
CARD_PAD = 20
CARD_GAP = 16
ROW_GAP = 12
BUTTON_GAP = 10
HEADER_HEIGHT = 36
FOOTER_HEIGHT = 34

T = LIGHT  # paleta ativa; apply_theme troca


def font(size_key: str = "body", bold: bool = False, mono: bool = False):
    return (MONO if mono else FONT, FS[size_key], "bold" if bold else "normal")


def apply_theme(root, dark: bool = False):
    global T
    T = DARK if dark else LIGHT
    if ctk:
        ctk.set_appearance_mode("dark" if dark else "light")
    root.configure(fg_color=T.bg) if ctk else root.configure(bg=T.bg)
    return T


def header(parent, app_name: str, tagline: str = ""):
    """Barra azul-marinho de 36 px + linha de destaque de 2 px."""
    bar = ctk.CTkFrame(parent, fg_color=NAVY, corner_radius=0, height=HEADER_HEIGHT)
    bar.pack(fill="x")
    bar.pack_propagate(False)
    ctk.CTkLabel(bar, text=app_name, font=(FONT, 13, "bold"), text_color=ON_NAVY).pack(side="left", padx=(14, 0))
    if tagline:
        ctk.CTkLabel(bar, text=f"  ·  {tagline}", font=(FONT, 12), text_color=ON_NAVY_MUTED).pack(side="left")
    accent = ctk.CTkFrame(parent, fg_color=T.blue, corner_radius=0, height=2)  # Tk não tem degradê: azul sólido
    accent.pack(fill="x")
    return bar


def footer(parent, left_text: str, right_text: str = "nexotool.com.br"):
    bar = ctk.CTkFrame(parent, fg_color=NAVY, corner_radius=0, height=FOOTER_HEIGHT)
    bar.pack(fill="x", side="bottom")
    bar.pack_propagate(False)
    ctk.CTkLabel(bar, text=left_text, font=(FONT, 12), text_color=ON_NAVY_MUTED).pack(side="left", padx=24)
    ctk.CTkLabel(bar, text=right_text, font=(FONT, 12), text_color=ON_NAVY_MUTED).pack(side="right", padx=24)
    return bar


def page_title(parent, title: str, subtitle: str = ""):
    box = ctk.CTkFrame(parent, fg_color="transparent")
    box.pack(fill="x", padx=PAGE_PAD[0], pady=(PAGE_PAD[1], 18))
    ctk.CTkLabel(box, text=title, font=(FONT, FS["page_title"], "bold"), text_color=T.text, anchor="w").pack(fill="x")
    if subtitle:
        ctk.CTkLabel(box, text=subtitle, font=(FONT, FS["subtitle"]), text_color=T.text_muted,
                     anchor="w", justify="left", wraplength=760).pack(fill="x", pady=(4, 0))
    return box


def card(parent, **pack):
    frame = ctk.CTkFrame(parent, fg_color=T.surface, border_color=T.border, border_width=1, corner_radius=RADIUS_CARD)
    frame.pack(fill="x", padx=PAGE_PAD[0], pady=(0, CARD_GAP), **pack)
    inner = ctk.CTkFrame(frame, fg_color="transparent")
    inner.pack(fill="both", expand=True, padx=CARD_PAD, pady=CARD_PAD - 4)
    return inner


def section_label(parent, text: str):
    return ctk.CTkLabel(parent, text=text.upper(), font=(FONT, FS["section"], "bold"), text_color=T.text_subtle, anchor="w")


def form_row(parent, label: str):
    """Linha com rótulo de 150 px à esquerda; devolve o frame da coluna de campo."""
    row = ctk.CTkFrame(parent, fg_color="transparent")
    row.pack(fill="x", pady=(0, ROW_GAP))
    ctk.CTkLabel(row, text=label, width=LABEL_WIDTH, anchor="w", font=(FONT, 13, "bold"), text_color=T.text).pack(side="left")
    field = ctk.CTkFrame(row, fg_color="transparent")
    field.pack(side="left", fill="x", expand=True)
    return field


def entry(parent, mono: bool = False, **kw):
    return ctk.CTkEntry(parent, height=CONTROL_HEIGHT, corner_radius=RADIUS_CONTROL, border_width=1,
                        fg_color=T.surface, border_color=T.border_strong, text_color=T.text,
                        font=(MONO if mono else FONT, 13), **kw)


def _button(parent, text, command, fg, hover, text_color, border):
    return ctk.CTkButton(parent, text=text, command=command, height=CONTROL_HEIGHT, width=BUTTON_MIN_WIDTH,
                         corner_radius=RADIUS_CONTROL, font=(FONT, 13, "bold"), fg_color=fg, hover_color=hover,
                         text_color=text_color, border_width=1, border_color=border)


def primary_button(parent, text, command=None):
    return _button(parent, text, command, T.blue, BLUE_HOVER, "#FFFFFF", T.blue)


def secondary_button(parent, text, command=None):
    return _button(parent, text, command, T.surface, T.surface_alt, T.text, T.border_strong)


def danger_button(parent, text, command=None):
    return _button(parent, text, command, T.surface, T.danger_soft, T.danger, "#7F1D1D" if T is DARK else "#FCA5A5")


def action_bar(parent, primary_text, on_primary, on_cancel=None):
    """Botão principal + Cancelar, alinhados à coluna dos campos (150 px)."""
    bar = ctk.CTkFrame(parent, fg_color="transparent")
    bar.pack(fill="x", padx=(LABEL_WIDTH, 0), pady=(4, 0))
    primary = primary_button(bar, primary_text, on_primary)
    primary.pack(side="left")
    cancel = danger_button(bar, "Cancelar", on_cancel)
    cancel.pack(side="left", padx=(BUTTON_GAP, 0))
    cancel.configure(state="disabled")
    return primary, cancel


def progress(parent):
    bar = ctk.CTkProgressBar(parent, height=8, corner_radius=4, fg_color=T.disabled_fill, progress_color=T.blue)
    bar.set(0)
    return bar


STATUS_COLORS = {"ready": "text_muted", "working": "text", "done": "success", "warn": "warning",
                 "cancelled": "warning", "error": "danger"}


def status_color(state: str) -> str:
    return getattr(T, STATUS_COLORS.get(state, "text_muted"))


def log_box(parent, **kw):
    return ctk.CTkTextbox(parent, fg_color=NAVY, text_color=LOG_TEXT, corner_radius=10,
                          font=(MONO, 12), border_width=0, **kw)
