# =============================================================================
# components/custom_widgets.py — Reusable custom KivyMD widgets
# KivyMD 1.2.0 + Kivy 2.3.x compatible
# =============================================================================

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.widget import Widget
from kivy.properties import StringProperty, ColorProperty
from kivy.animation import Animation
from kivy.lang import Builder
from kivy.clock import Clock
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.dialog import MDDialog


Builder.load_string("""
# ── OrangeButton ─────────────────────────────────────────────────────────────
<OrangeButton@MDRaisedButton>:
    md_bg_color: app.theme_cls.primary_color
    text_color: 1, 1, 1, 1
    elevation: 0
    font_size: "15sp"
    size_hint_y: None
    height: "52dp"
    radius: [26, 26, 26, 26]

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

# ── SnackbarCard — our own snackbar replacement ───────────────────────────────
<_SnackbarCard>:
    orientation: "horizontal"
    size_hint: None, None
    size: "300dp", "50dp"
    md_bg_color: root.bg_color
    radius: [10, 10, 10, 10]
    elevation: 0
    padding: ["16dp", "0dp"]
    opacity: 0
    pos_hint: {"center_x": 0.5}

    MDLabel:
        text: root.message
        theme_text_color: "Custom"
        text_color: 1, 1, 1, 1
        font_size: "13sp"
        valign: "center"
        shorten: True
        shorten_from: "right"
""")


class InfoRow(BoxLayout):
    icon = StringProperty("information")
    text = StringProperty("")


class AvatarCircle(BoxLayout):
    initials = StringProperty("?")
    bg_color = ColorProperty([1, 0.42, 0, 1])


class _SnackbarCard(MDCard):
    """Minimal snackbar card that works on KivyMD 1.2.0 + Kivy 2.3.x."""
    from kivy.properties import StringProperty, ColorProperty
    message = StringProperty("")
    bg_color = ColorProperty([0.2, 0.2, 0.2, 0.95])


# ─── Utility Functions ────────────────────────────────────────────────────────

def show_snackbar(message: str, duration: float = 3.0, bg_color=None):
    """Show a floating snackbar notification using our own MDCard widget."""
    from kivy.app import App
    from kivy.uix.floatlayout import FloatLayout

    # Try the KivyMD Snackbar first (works if API matches)
    try:
        from kivymd.uix.snackbar import Snackbar
        snack = Snackbar()
        # KivyMD 1.2.0 new-style: add a label child
        try:
            from kivymd.uix.snackbar import MDSnackbarLabel
            label = MDSnackbarLabel(text=message)
            snack.add_widget(label)
        except ImportError:
            # Older build — set attribute directly
            snack.text = message
        snack.duration = duration
        if bg_color:
            snack.bg_color = bg_color
        snack.open()
        return
    except Exception:
        pass

    # Fallback: float a custom card on the root window
    _show_custom_snackbar(message, duration, bg_color)


def _show_custom_snackbar(message: str, duration: float, bg_color=None):
    """Fallback snackbar using a floating MDCard on the root Window."""
    from kivy.core.window import Window
    from kivy.uix.floatlayout import FloatLayout

    color = bg_color if bg_color else [0.15, 0.15, 0.15, 0.95]

    card = _SnackbarCard(
        message=message,
        bg_color=color,
        pos_hint={"center_x": 0.5, "y": 0.04},
        size_hint=(0.92, None),
        height="52dp",
    )

    # Add to the root layout
    root = Window.children[0] if Window.children else None
    if root is None:
        return

    root.add_widget(card)
    # Fade in
    Animation(opacity=1, duration=0.25).start(card)
    # Fade out + remove after duration
    def _remove(dt):
        anim = Animation(opacity=0, duration=0.25)
        anim.bind(on_complete=lambda *a: root.remove_widget(card))
        anim.start(card)

    Clock.schedule_once(_remove, duration)


def show_success_snackbar(message: str):
    show_snackbar(message, bg_color=[0.15, 0.55, 0.24, 0.95])


def show_error_snackbar(message: str):
    show_snackbar(message, bg_color=[0.72, 0.20, 0.28, 0.95])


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
            ),
            MDRaisedButton(
                text="CONFIRM",
                md_bg_color=[1, 0.42, 0, 1],
                elevation=0,
            ),
        ],
    )
    dialog.buttons[0].on_release = lambda: (dialog.dismiss(), on_cancel() if on_cancel else None)
    dialog.buttons[1].on_release = lambda: (dialog.dismiss(), on_confirm() if on_confirm else None)
    return dialog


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
