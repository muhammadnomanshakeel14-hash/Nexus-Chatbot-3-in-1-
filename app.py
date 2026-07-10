"""
NEXUS (Nexus Chatbot) — GUI Application
-----------------------------------
A luxury-themed, multi-persona Groq chat terminal built with customtkinter.

Architecture (mirrors the original spec, upgraded to a GUI):
    1. Environment Security Manager -> config.py loads GROQ_API_KEY from .env
    2. Structured Context Array      -> per-persona message history (system/
                                        user/assistant roles) kept in memory
    3. Runtime Loop & Memory Vault   -> each persona keeps its OWN running
                                        history, so switching personas swaps
                                        context instead of erasing it
"""

import os
import threading
import tkinter as tk
from datetime import datetime

import customtkinter as ctk
from PIL import Image

from config import (
    APP_NAME, APP_SUBTITLE, COLORS, FONT_FAMILY,
    PERSONAS, DEFAULT_PERSONA_KEY, get_persona, GROQ_API_KEY,
)
from groq_client import send_chat, GroqError

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")

ctk.set_appearance_mode("dark")


class NexusApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title(APP_NAME)
        self.geometry("1180x760")
        self.minsize(980, 640)
        self.configure(fg_color=COLORS["bg_primary"])

        # Per-persona conversation memory: {persona_key: [ {role, content}, ... ]}
        self.histories = {p["key"]: [] for p in PERSONAS}
        self.active_persona_key = DEFAULT_PERSONA_KEY
        self.is_sending = False

        self._load_images()
        self._build_layout()
        self._select_persona(self.active_persona_key)

        if not GROQ_API_KEY:
            self._append_system_notice(
                "⚠ No GROQ_API_KEY detected. Copy .env.example to .env and add your "
                "key, then restart NEXUS."
            )

    # ------------------------------------------------------------------ #
    # Assets
    # ------------------------------------------------------------------ #
    def _load_images(self):
        logo_path = os.path.join(ASSETS_DIR, "nexus_logo.png")
        watermark_path = os.path.join(ASSETS_DIR, "nexus_watermark.png")

        logo_img = Image.open(logo_path)
        logo_ratio = logo_img.width / logo_img.height
        logo_h = 72
        logo_w = int(logo_h * logo_ratio)
        self.logo_image = ctk.CTkImage(
            light_image=logo_img, dark_image=logo_img,
            size=(logo_w, logo_h),
        )

        wm_img = Image.open(watermark_path)
        # Scale watermark to a large, centered size for the chat backdrop
        wm_ratio = wm_img.width / wm_img.height
        wm_h = 340
        wm_w = int(wm_h * wm_ratio)
        self.watermark_image = ctk.CTkImage(
            light_image=wm_img, dark_image=wm_img,
            size=(wm_w, wm_h),
        )

    # ------------------------------------------------------------------ #
    # Layout
    # ------------------------------------------------------------------ #
    def _build_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_main_panel()

    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(
            self, width=260, fg_color=COLORS["bg_secondary"],
            corner_radius=0, border_width=0,
        )
        sidebar.grid(row=0, column=0, sticky="nswe")
        sidebar.grid_propagate(False)

        # Logo + brand
        logo_label = ctk.CTkLabel(sidebar, image=self.logo_image, text="")
        logo_label.pack(pady=(30, 4))

        brand = ctk.CTkLabel(
            sidebar, text=APP_NAME,
            font=(FONT_FAMILY, 19, "bold"),
            text_color=COLORS["gold"],
        )
        brand.pack(pady=(0, 2))

        subtitle = ctk.CTkLabel(
            sidebar, text=APP_SUBTITLE,
            font=(FONT_FAMILY, 11),
            text_color=COLORS["text_muted"],
        )
        subtitle.pack(pady=(0, 24))

        divider = ctk.CTkFrame(sidebar, height=1, fg_color=COLORS["border"])
        divider.pack(fill="x", padx=24, pady=(0, 20))

        section_label = ctk.CTkLabel(
            sidebar, text="INTELLIGENCE PERSONAS",
            font=(FONT_FAMILY, 10, "bold"),
            text_color=COLORS["silver_dim"],
        )
        section_label.pack(anchor="w", padx=24, pady=(0, 10))

        self.persona_buttons = {}
        for persona in PERSONAS:
            card = self._build_persona_card(sidebar, persona)
            card.pack(fill="x", padx=16, pady=6)
            self.persona_buttons[persona["key"]] = card

        # Clear chat button
        clear_btn = ctk.CTkButton(
            sidebar, text="Clear This Conversation",
            font=(FONT_FAMILY, 11),
            fg_color="transparent",
            hover_color=COLORS["bg_elevated"],
            border_width=1, border_color=COLORS["border"],
            text_color=COLORS["silver"],
            command=self._clear_active_history,
        )
        clear_btn.pack(side="bottom", fill="x", padx=16, pady=20)

        footer = ctk.CTkLabel(
            sidebar, text="Crafted by Noman  •  Powered by Groq",
            font=(FONT_FAMILY, 9),
            text_color=COLORS["text_muted"],
        )
        footer.pack(side="bottom", pady=(0, 6))

    def _build_persona_card(self, parent, persona):
        card = ctk.CTkFrame(
            parent, fg_color=COLORS["bg_elevated"],
            corner_radius=10, border_width=1, border_color=COLORS["border"],
            cursor="hand2",
        )

        name_lbl = ctk.CTkLabel(
            card, text=persona["name"],
            font=(FONT_FAMILY, 13, "bold"),
            text_color=COLORS["text_primary"], anchor="w",
        )
        name_lbl.pack(fill="x", padx=12, pady=(10, 0))

        tag_lbl = ctk.CTkLabel(
            card, text=persona["tagline"],
            font=(FONT_FAMILY, 10),
            text_color=COLORS["silver_dim"], anchor="w",
        )
        tag_lbl.pack(fill="x", padx=12, pady=(0, 2))

        model_lbl = ctk.CTkLabel(
            card, text=persona["model"],
            font=("Consolas", 9),
            text_color=COLORS["gold"], anchor="w",
        )
        model_lbl.pack(fill="x", padx=12, pady=(0, 10))

        for widget in (card, name_lbl, tag_lbl, model_lbl):
            widget.bind("<Button-1>", lambda e, k=persona["key"]: self._select_persona(k))

        card._name_lbl = name_lbl
        card._tag_lbl = tag_lbl
        return card

    def _build_main_panel(self):
        main = ctk.CTkFrame(self, fg_color=COLORS["bg_primary"], corner_radius=0)
        main.grid(row=0, column=1, sticky="nswe")
        main.grid_rowconfigure(1, weight=1)
        main.grid_columnconfigure(0, weight=1)

        # Header
        header = ctk.CTkFrame(main, fg_color=COLORS["bg_primary"], height=64, corner_radius=0)
        header.grid(row=0, column=0, sticky="we", padx=24, pady=(20, 0))

        self.active_persona_title = ctk.CTkLabel(
            header, text="", font=(FONT_FAMILY, 20, "bold"),
            text_color=COLORS["text_primary"], anchor="w",
        )
        self.active_persona_title.pack(anchor="w")

        self.active_persona_sub = ctk.CTkLabel(
            header, text="", font=(FONT_FAMILY, 11),
            text_color=COLORS["gold"], anchor="w",
        )
        self.active_persona_sub.pack(anchor="w")

        divider = ctk.CTkFrame(main, height=1, fg_color=COLORS["border"])
        divider.grid(row=0, column=0, sticky="swe", padx=24, pady=(50, 0))

        # Chat area with watermark backdrop
        chat_container = ctk.CTkFrame(main, fg_color=COLORS["bg_primary"], corner_radius=0)
        chat_container.grid(row=1, column=0, sticky="nswe", padx=24, pady=16)
        chat_container.grid_rowconfigure(0, weight=1)
        chat_container.grid_columnconfigure(0, weight=1)

        # Watermark sits behind the scroll frame
        watermark_lbl = ctk.CTkLabel(chat_container, image=self.watermark_image, text="")
        watermark_lbl.place(relx=0.5, rely=0.5, anchor="center")

        self.chat_scroll = ctk.CTkScrollableFrame(
            chat_container, fg_color="transparent",
            scrollbar_button_color=COLORS["border"],
            scrollbar_button_hover_color=COLORS["gold"],
        )
        self.chat_scroll.grid(row=0, column=0, sticky="nswe")
        self.chat_scroll.grid_columnconfigure(0, weight=1)

        # Input row
        input_row = ctk.CTkFrame(main, fg_color=COLORS["bg_primary"], corner_radius=0)
        input_row.grid(row=2, column=0, sticky="we", padx=24, pady=(0, 22))
        input_row.grid_columnconfigure(0, weight=1)

        self.input_box = ctk.CTkTextbox(
            input_row, height=52, fg_color=COLORS["bg_input"],
            border_width=1, border_color=COLORS["border"],
            text_color=COLORS["text_primary"],
            font=(FONT_FAMILY, 13), wrap="word",
        )
        self.input_box.grid(row=0, column=0, sticky="we", padx=(0, 10))
        self.input_box.bind("<Return>", self._on_enter_pressed)
        self.input_box.bind("<Shift-Return>", lambda e: None)

        self.send_btn = ctk.CTkButton(
            input_row, text="Send", width=100, height=52,
            font=(FONT_FAMILY, 13, "bold"),
            fg_color=COLORS["gold"], hover_color=COLORS["gold_bright"],
            text_color="#161310",
            command=self._on_send_clicked,
        )
        self.send_btn.grid(row=0, column=1)

    # ------------------------------------------------------------------ #
    # Persona switching
    # ------------------------------------------------------------------ #
    def _select_persona(self, key):
        self.active_persona_key = key
        persona = get_persona(key)

        for pkey, card in self.persona_buttons.items():
            if pkey == key:
                card.configure(border_color=COLORS["gold"], fg_color=COLORS["bg_elevated"])
                card._name_lbl.configure(text_color=COLORS["gold"])
            else:
                card.configure(border_color=COLORS["border"], fg_color=COLORS["bg_elevated"])
                card._name_lbl.configure(text_color=COLORS["text_primary"])

        self.active_persona_title.configure(text=persona["name"])
        self.active_persona_sub.configure(
            text=f"{persona['tagline']}  ·  {persona['model']}"
        )

        self._render_history(key)

    def _clear_active_history(self):
        self.histories[self.active_persona_key] = []
        self._render_history(self.active_persona_key)

    # ------------------------------------------------------------------ #
    # Chat rendering
    # ------------------------------------------------------------------ #
    def _render_history(self, key):
        for widget in self.chat_scroll.winfo_children():
            widget.destroy()

        history = self.histories[key]
        if not history:
            self._render_bubble(
                "assistant",
                f"{get_persona(key)['name']} is ready. Ask me anything.",
                is_placeholder=True,
            )
            return

        for msg in history:
            self._render_bubble(msg["role"], msg["content"])

    def _render_bubble(self, role, content, is_placeholder=False):
        is_user = role == "user"
        align = "e" if is_user else "w"
        bubble_color = COLORS["gold"] if is_user else COLORS["bg_elevated"]
        text_color = "#161310" if is_user else (
            COLORS["text_muted"] if is_placeholder else COLORS["text_primary"]
        )

        row = ctk.CTkFrame(self.chat_scroll, fg_color="transparent")
        row.pack(fill="x", pady=6, anchor=align)

        bubble = ctk.CTkFrame(
            row, fg_color=bubble_color, corner_radius=14,
            border_width=0 if is_user else 1,
            border_color=COLORS["border"],
        )
        bubble.pack(side="right" if is_user else "left", padx=8)

        label = ctk.CTkLabel(
            bubble, text=content, font=(FONT_FAMILY, 13),
            text_color=text_color, justify="left",
            wraplength=560, anchor="w",
        )
        label.pack(padx=16, pady=12)

        self.chat_scroll._parent_canvas.yview_moveto(1.0)

    def _append_system_notice(self, text):
        row = ctk.CTkFrame(self.chat_scroll, fg_color="transparent")
        row.pack(fill="x", pady=8)
        lbl = ctk.CTkLabel(
            row, text=text, font=(FONT_FAMILY, 11, "italic"),
            text_color=COLORS["error"], wraplength=700, justify="center",
        )
        lbl.pack()

    # ------------------------------------------------------------------ #
    # Sending messages
    # ------------------------------------------------------------------ #
    def _on_enter_pressed(self, event):
        if event.state & 0x0001:  # Shift held -> allow newline
            return
        self._on_send_clicked()
        return "break"

    def _on_send_clicked(self):
        if self.is_sending:
            return
        text = self.input_box.get("1.0", "end").strip()
        if not text:
            return

        self.input_box.delete("1.0", "end")
        key = self.active_persona_key
        persona = get_persona(key)

        # Wipe placeholder if this is the first real message
        if not self.histories[key]:
            for widget in self.chat_scroll.winfo_children():
                widget.destroy()

        self.histories[key].append({"role": "user", "content": text})
        self._render_bubble("user", text)
        self._render_typing_indicator()

        self.is_sending = True
        self.send_btn.configure(state="disabled", text="…")

        thread = threading.Thread(target=self._call_groq, args=(key, persona), daemon=True)
        thread.start()

    def _render_typing_indicator(self):
        self._typing_row = ctk.CTkFrame(self.chat_scroll, fg_color="transparent")
        self._typing_row.pack(fill="x", pady=6, anchor="w")
        bubble = ctk.CTkFrame(
            self._typing_row, fg_color=COLORS["bg_elevated"], corner_radius=14,
            border_width=1, border_color=COLORS["border"],
        )
        bubble.pack(side="left", padx=8)
        ctk.CTkLabel(
            bubble, text="thinking…", font=(FONT_FAMILY, 12, "italic"),
            text_color=COLORS["silver_dim"],
        ).pack(padx=16, pady=12)
        self.chat_scroll._parent_canvas.yview_moveto(1.0)

    def _call_groq(self, key, persona):
        try:
            reply = send_chat(
                model=persona["model"],
                system_prompt=persona["system_prompt"],
                history=self.histories[key],
            )
            self.after(0, self._on_groq_success, key, reply)
        except GroqError as e:
            self.after(0, self._on_groq_error, str(e))
        except Exception as e:
            self.after(0, self._on_groq_error, f"Unexpected error: {e}")

    def _on_groq_success(self, key, reply):
        self._typing_row.destroy()
        self.histories[key].append({"role": "assistant", "content": reply})
        if key == self.active_persona_key:
            self._render_bubble("assistant", reply)
        self._reset_send_state()

    def _on_groq_error(self, message):
        self._typing_row.destroy()
        self._append_system_notice(f"⚠ {message}")
        self._reset_send_state()

    def _reset_send_state(self):
        self.is_sending = False
        self.send_btn.configure(state="normal", text="Send")


def run():
    app = NexusApp()
    app.mainloop()
