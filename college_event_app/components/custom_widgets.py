# =============================================================================
# components/custom_widgets.py — Reusable custom KivyMD widgets
# =============================================================================

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.widget import Widget
from kivy.properties import StringProperty, ColorProperty, NumericProperty, BooleanProperty
from kivy.animation import Animation
from kivy.lang import Builder
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.snackbar import Snackbar
from kivymd.uix.progressbar import MDProgressBar


Builder.load_string("""
# ── OrangeButton ─────────────────────────────────────────────────────────────
<OrangeButton@MDRaisedButton>:
    md_bg_color: app.theme_cls.primary_color
    text_color: 1, 1, 1, 1
    elevation: 4
    font_size: "15sp"
    size_hint_y: None
    height: "52dp"
    radius: [26]

# ── SecondaryButton ───────────────────────────────────────────────────────────
<SecondaryButton@MDFlatButton>:
    text_color: app.theme_cls.primary_color

# ── SectionLabel ─────────────────────────────────────────────────────────────
<SectionLabel@MDLabel>:
    font_style: "H6"
    theme_text_color: "Custom"
    text_color: 1, 1, 1, 1
    bold: True
    size_hint_y: None
    height: self.texture_size[1] + dp(8)

# ── SubLabel ─────────────────────────────────────────────────────────────────
<SubLabel@MDLabel>:
    font_style: "Caption"
    theme_text_color: "Custom"
    text_color: 0.7, 0.7, 0.7, 1

# ── InfoRow ───────────────────────────────────────────────────────────────────
<InfoRow>:
    orientation: "horizontal"
    size_hint_y: None
    height: "36dp"
    spacing: "12dp"
    MDIcon:
        icon: root.icon
        theme_text_color: "Custom"
        text_color: app.theme_cls.primary_color
        size_hint_x: None
        width: "24dp"
    MDLabel:
        text: root.text
        theme_text_color: "Custom"
        text_color: 0.85, 0.85, 0.85, 1
        font_size: "14sp"

# ── DividerLine ───────────────────────────────────────────────────────────────
<DividerLine@Widget>:
    size_hint_y: None
    height: "1dp"
    canvas:
        Color:
            rgba: 0.18, 0.18, 0.18, 1
        Rectangle:
            pos: self.pos
            size: self.size

# ── AvatarCircle ──────────────────────────────────────────────────────────────
<AvatarCircle>:
    size_hint: None, None
    size: "80dp", "80dp"
    canvas.before:
        Color:
            rgba: root.bg_color
        Ellipse:
            pos: self.pos
            size: self.size
    MDLabel:
        text: root.initials
        halign: "center"
        valign: "middle"
        font_style: "H5"
        bold: True
        theme_text_color: "Custom"
        text_color: 1, 1, 1, 1
        size: root.size
        pos: root.pos
""")


class InfoRow(BoxLayout):
    icon = StringProperty("information")
    text = StringProperty("")


class AvatarCircle(BoxLayout):
    initials = StringProperty("?")
    bg_color = ColorProperty([1, 0.42, 0, 1])


# ─── Utility Functions ────────────────────────────────────────────────────────

def show_snackbar(message: str, duration: float = 3.0, bg_color=None):
    """Show a bottom snackbar notification."""
    snack = Snackbar(
        text=message,
        snackbar_x="8dp",
        snackbar_y="8dp",
        size_hint_x=0.98,
        duration=duration,
    )
    if bg_color:
        snack.bg_color = bg_color
    snack.open()


def show_success_snackbar(message: str):
    show_snackbar(message, bg_color=[0.27, 0.68, 0.31, 1])


def show_error_snackbar(message: str):
    show_snackbar(message, bg_color=[0.81, 0.40, 0.46, 1])


def make_confirm_dialog(title: str, text: str,
                        on_confirm=None, on_cancel=None) -> MDDialog:
    dialog = MDDialog(
        title=title,
        text=text,
        buttons=[
            MDFlatButton(
                text="CANCEL",
                theme_text_color="Custom",
                text_color=[0.7, 0.7, 0.7, 1],
                on_release=lambda x: (dialog.dismiss(), on_cancel() if on_cancel else None),
            ),
            MDRaisedButton(
                text="CONFIRM",
                md_bg_color=[1, 0.42, 0, 1],
                on_release=lambda x: (dialog.dismiss(), on_confirm() if on_confirm else None),
            ),
        ],
    )
    return dialog


def animate_button_press(button):
    """Quick scale-down/up animation for button tap feedback."""
    anim = Animation(scale=0.94, duration=0.07) + Animation(scale=1.0, duration=0.07)
    anim.start(button)


def fade_in_widget(widget, duration: float = 0.35):
    """Fade a widget in from opacity 0."""
    widget.opacity = 0
    Animation(opacity=1, duration=duration).start(widget)


def slide_up_widget(widget, distance: float = 40, duration: float = 0.4):
    """Slide widget up from below."""
    orig_y = widget.y
    widget.y = orig_y - distance
    widget.opacity = 0
    anim = Animation(y=orig_y, opacity=1, duration=duration, t="out_cubic")
    anim.start(widget)
