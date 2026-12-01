main.py# -*- coding: utf-8 -*-
"""
KORA AI ENGINE - DUAL-CHARACTER ROLEPLAY AUDIO/VISUAL ENGINE
UPDATED:
1. EDIT SCREEN BACK BUTTON RETURNS TO CHARACTER CARD PANEL (EDIT & PLAY SCREEN)
2. NOTIFICATIONS (TOASTS) AUTO-DISMISS IN 1.2 SECONDS WITHOUT BLOCKING
3. LIVE COLOR STUDIO IN PLAYER WITH ONLY TWO SLIDERS: FAIR (गोरा) & PINK (गुलाबी टोन)
4. PERFECT AUTO-CENTER SCROLL & RESUME FROM STOPPED SCENE
"""

import os
import sys
import io
import time
import json
import shutil
import base64
import random
import threading
import traceback
import urllib.request
import urllib.error
import urllib.parse
import ssl
import re
import webbrowser
import http.server
import socketserver

from kivy.app import App
from kivy.lang import Builder
from kivy.core.window import Window
from kivy.core.clipboard import Clipboard
from kivy.core.text import LabelBase
from kivy.metrics import dp
from kivy.clock import Clock
from kivy.animation import Animation
from kivy.utils import platform
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.stencilview import StencilView
from kivy.uix.widget import Widget
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.label import Label
from kivy.uix.image import AsyncImage
from kivy.uix.popup import Popup
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.anchorlayout import AnchorLayout
from kivy.properties import NumericProperty, StringProperty, BooleanProperty, ObjectProperty, DictProperty
from kivy.core.audio import SoundLoader

Window.clearcolor = (0.015, 0.02, 0.027, 1)
Window.softinput_mode = 'below_target'

# ================================================================
# ANDROID PORTRAIT FIX
# ================================================================
if platform == 'android':
    try:
        from jnius import autoclass
        ActivityInfo = autoclass('android.content.pm.ActivityInfo')
        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        PythonActivity.mActivity.setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_PORTRAIT)
    except Exception as e:
        print(f"Orientation fix error: {e}")

# ==============================================================================
# CLASS LOADER FIX (ANDROID THREAD FIX)
# ==============================================================================
if platform == 'android':
    try:
        from jnius import autoclass
        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        Thread = autoclass('java.lang.Thread')
        Thread.currentThread().setContextClassLoader(PythonActivity.mActivity.getClassLoader())
    except Exception as e:
        print(f"Thread fix error: {e}")

KV = '''
<GalleryImageButton@ButtonBehavior+FloatLayout>:
    on_release: app.open_media_selector('character_image_a', is_video=False)

<GalleryImageBButton@ButtonBehavior+FloatLayout>:
    on_release: app.open_media_selector('character_image_b', is_video=False)

<PosterImageButton@ButtonBehavior+FloatLayout>:
    on_release: app.open_media_selector('poster_image', is_video=False)

<CharacterCardWidget>:
    orientation: 'vertical'
    size_hint: (None, None)
    width: dp(310)   
    height: dp(540)  
    spacing: dp(10)
    pos_hint: {'center_x': 0.5}

    BoxLayout:
        orientation: 'vertical'
        size_hint: (None, None)
        width: dp(310)
        height: dp(480)
        padding: dp(12)
        spacing: dp(8)
        canvas.before:
            Color:
                rgba: (0.04, 0.05, 0.07, 1)
            RoundedRectangle:
                pos: self.pos
                size: self.size
                radius: [dp(12)]
            Color:
                rgba: (0.0, 0.88, 1.0, 0.8)
            Line:
                rounded_rectangle: (self.x, self.y, self.width, self.height, dp(12))
                width: dp(1.5)

        Label:
            text: "[b][color=00e5ff]ROLEPLAY CARD " + root.card_id_str + "[/color][/b]"
            markup: True
            font_size: '15sp'
            size_hint_y: None
            height: dp(25)
            halign: 'center'

        AnchorLayout:
            anchor_x: 'center'
            anchor_y: 'center'
            size_hint: (1, 1)

            StencilView:
                size_hint: (1, 1)
                canvas.before:
                    Color:
                        rgba: (0.1, 0.12, 0.16, 1)
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(8)]

                # 🌟 बाहर हमेशा कॉमिक्स का फ्रंट कवर (पोस्टर इमेज) दिखेगा
                AsyncImage:
                    source: root.poster_path if root.poster_path else (root.img_path if root.img_path else "")
                    opacity: 1 if (root.poster_path or root.img_path) else 0
                    allow_stretch: True
                    keep_ratio: False
                    pos: self.parent.pos
                    size: self.parent.size

                Label:
                    text: "No Poster Selected\\n(Edit to Add Cover)" if not root.poster_path and not root.img_path else ""
                    font_size: '11sp'
                    color: (0.5, 0.55, 0.65, 1)
                    halign: 'center'
                    pos_hint: {'center_x': 0.5, 'center_y': 0.5}

        BoxLayout:
            orientation: 'horizontal'
            size_hint: (1, None)
            height: dp(40)
            spacing: dp(8)

            BoxLayout:
                orientation: 'vertical'
                size_hint: (1, 1)
                padding: dp(4)
                canvas.before:
                    Color:
                        rgba: (0.08, 0.10, 0.14, 1)
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(6)]
                Label:
                    text: "[color=88a0b0]Title:[/color] " + (root.char_name if root.char_name else "Story")
                    markup: True
                    font_size: '11sp'
                    halign: 'center'
                    text_size: self.size

            BoxLayout:
                orientation: 'vertical'
                size_hint: (1, 1)
                padding: dp(4)
                canvas.before:
                    Color:
                        rgba: (0.08, 0.10, 0.14, 1)
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(6)]
                Label:
                    text: "[color=88a0b0]Role:[/color] " + (root.char_roll if root.char_roll else "Roleplay")
                    markup: True
                    font_size: '11sp'
                    halign: 'center'
                    text_size: self.size

    BoxLayout:
        orientation: 'horizontal'
        size_hint: (1, None)
        height: dp(45)
        spacing: dp(10)

        Button:
            text: "EDIT ROLEPLAY"
            bold: True
            font_size: '13sp'
            background_normal: ''
            background_color: (0.12, 0.48, 0.88, 1)
            on_release: app.switch_to_edit_screen_for(root.card_index)

        Button:
            text: "PLAY CINEMATIC"
            bold: True
            font_size: '13sp'
            background_normal: ''
            background_color: (0.0, 0.85, 0.45, 1)
            color: (0, 0, 0, 1)
            on_release: app.switch_to_chat_screen(card_index=root.card_index)

ScreenManager:
    id: sm

    # 1. होम स्क्रीन
    Screen:
        name: 'home_screen'
        FloatLayout:
            padding: dp(15)

            BoxLayout:
                orientation: 'vertical'
                size_hint: (1, 1)
                padding: [dp(15), dp(55), dp(15), dp(15)]
                spacing: dp(15)
                pos_hint: {'center_x': 0.5, 'center_y': 0.5}

                BoxLayout:
                    orientation: 'vertical'
                    size_hint: (1, 1)
                    padding: dp(12)
                    canvas.before:
                        Color:
                            rgba: (0.04, 0.05, 0.07, 1)
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [dp(12)]
                        Color:
                            rgba: (0.0, 0.88, 1.0, 0.8)
                        Line:
                            rounded_rectangle: (self.x, self.y, self.width, self.height, dp(12))
                            width: dp(1.5)

                    FloatLayout:
                        Label:
                            text: "[b][color=ffffff]Kora[/color] [color=00e5ff]Roleplay Studio[/color][/b]\\n[size=13sp][color=ffea00]Dual Character Sequential Dialogue Engine[/color][/size]"
                            markup: True
                            font_size: '22sp'
                            halign: 'center'
                            pos_hint: {'center_x': 0.5, 'center_y': 0.5}

                Button:
                    text: "CHOOSE ROLEPLAY CARDS"
                    size_hint: (1, None)
                    height: dp(52)
                    bold: True
                    font_size: '15sp'
                    background_normal: ''
                    background_color: (0.0, 0.9, 0.46, 1)
                    color: (0, 0, 0, 1)
                    on_release: app.switch_to_character_screen()

            Button:
                text: "⚙ Setting"
                size_hint: (None, None)
                width: dp(85)
                height: dp(35)
                font_size: '12sp'
                bold: True
                background_normal: ''
                background_color: (0.12, 0.48, 0.88, 1)
                pos_hint: {'right': 0.98, 'top': 0.98}
                on_release: app.open_setting_popup()

    # 2. कार्ड स्क्रीन (एडिट और प्ले वाला मुख्य पैनल)
    Screen:
        name: 'character_screen'
        FloatLayout:
            ScrollView:
                size_hint: (1, 1)
                do_scroll_x: False

                GridLayout:
                    id: character_cards_grid
                    cols: 1
                    spacing: dp(20)
                    size_hint_y: None
                    height: self.minimum_height
                    padding: [dp(10), dp(60), dp(10), dp(40)]

                    CharacterCardWidget:
                        card_index: 1
                        card_id_str: "1"
                        char_name: app.card_names[1]
                        char_roll: app.card_rolls[1]
                        poster_path: app.card_posters[1]
                        img_path: app.card_imgs[1]
                        img_path_b: app.card_imgs_b[1]
                    CharacterCardWidget:
                        card_index: 2
                        card_id_str: "2"
                        char_name: app.card_names[2]
                        char_roll: app.card_rolls[2]
                        poster_path: app.card_posters[2]
                        img_path: app.card_imgs[2]
                        img_path_b: app.card_imgs_b[2]
                    CharacterCardWidget:
                        card_index: 3
                        card_id_str: "3"
                        char_name: app.card_names[3]
                        char_roll: app.card_rolls[3]
                        poster_path: app.card_posters[3]
                        img_path: app.card_imgs[3]
                        img_path_b: app.card_imgs_b[3]
                    CharacterCardWidget:
                        card_index: 4
                        card_id_str: "4"
                        char_name: app.card_names[4]
                        char_roll: app.card_rolls[4]
                        poster_path: app.card_posters[4]
                        img_path: app.card_imgs[4]
                        img_path_b: app.card_imgs_b[4]

            Button:
                text: "< Back"
                size_hint: (None, None)
                width: dp(65)
                height: dp(30)
                font_size: '12sp'
                bold: True
                background_normal: ''
                background_color: (0.0, 0.88, 1.0, 0.2)
                color: (0.0, 0.88, 1.0, 1)
                pos_hint: {'x': 0.02, 'top': 0.98}
                on_release: app.switch_to_home_screen()

    # 3. एडिट स्क्रीन
    Screen:
        name: 'edit_screen'
        FloatLayout:
            padding: dp(8)
            
            BoxLayout:
                orientation: 'vertical'
                size_hint: (1, 1)
                padding: [dp(10), dp(54), dp(10), dp(10)]
                spacing: dp(10)
                pos_hint: {'center_x': 0.5, 'center_y': 0.5}
                canvas.before:
                    Color:
                        rgba: (0.04, 0.05, 0.07, 1)
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(12)]
                    Color:
                        rgba: (0.0, 0.88, 1.0, 0.8)
                    Line:
                        rounded_rectangle: (self.x, self.y, self.width, self.height, dp(12))
                        width: dp(1.5)

                Label:
                    text: "[b][color=00e5ff]EDIT ROLEPLAY SCENE (" + app.current_active_card_str + ")[/color][/b] - [color=ffea00]" + app.current_selected_chapter + "[/color]"
                    markup: True
                    font_size: '14sp'
                    size_hint_y: None
                    height: dp(26)
                    halign: 'center'

                ScrollView:
                    size_hint: (1, 1)
                    do_scroll_x: False

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: dp(12)
                        padding: [dp(2), dp(6), dp(2), dp(16)]

                        # 🌟 DUAL CHARACTERS: IMAGE A & IMAGE B
                        BoxLayout:
                            orientation: 'horizontal'
                            size_hint: (1, None)
                            height: dp(160)
                            spacing: dp(10)

                            # CHARACTER A
                            BoxLayout:
                                orientation: 'vertical'
                                size_hint: (1, 1)
                                spacing: dp(4)

                                Label:
                                    text: "[b][color=00e5ff]CHARACTER A (Left)[/color][/b]"
                                    markup: True
                                    font_size: '12sp'
                                    size_hint_y: None
                                    height: dp(16)

                                GalleryImageButton:
                                    size_hint: (1, 1)
                                    canvas.before:
                                        Color:
                                            rgba: (0.08, 0.11, 0.16, 1)
                                        RoundedRectangle:
                                            pos: self.pos
                                            size: self.size
                                            radius: [dp(8)]
                                        Color:
                                            rgba: (0.0, 0.88, 1.0, 0.8)
                                        Line:
                                            rounded_rectangle: (self.x, self.y, self.width, self.height, dp(8))
                                            width: dp(1.2)
                                    AsyncImage:
                                        source: app.character_img_a_path
                                        opacity: 1 if app.character_img_a_path else 0
                                        allow_stretch: True
                                        keep_ratio: True
                                        pos_hint: {'center_x': 0.5, 'center_y': 0.5}
                                    Label:
                                        text: "Tap Image A" if not app.character_img_a_path else ""
                                        font_size: '11sp'
                                        color: (0.6, 0.7, 0.8, 1)
                                        pos_hint: {'center_x': 0.5, 'center_y': 0.5}

                            # CHARACTER B
                            BoxLayout:
                                orientation: 'vertical'
                                size_hint: (1, 1)
                                spacing: dp(4)

                                Label:
                                    text: "[b][color=ffea00]CHARACTER B (Right)[/color][/b]"
                                    markup: True
                                    font_size: '12sp'
                                    size_hint_y: None
                                    height: dp(16)

                                GalleryImageBButton:
                                    size_hint: (1, 1)
                                    canvas.before:
                                        Color:
                                            rgba: (0.08, 0.11, 0.16, 1)
                                        RoundedRectangle:
                                            pos: self.pos
                                            size: self.size
                                            radius: [dp(8)]
                                        Color:
                                            rgba: (1.0, 0.9, 0.0, 0.8)
                                        Line:
                                            rounded_rectangle: (self.x, self.y, self.width, self.height, dp(8))
                                            width: dp(1.2)
                                    AsyncImage:
                                        source: app.character_img_b_path
                                        opacity: 1 if app.character_img_b_path else 0
                                        allow_stretch: True
                                        keep_ratio: True
                                        pos_hint: {'center_x': 0.5, 'center_y': 0.5}
                                    Label:
                                        text: "Tap Image B" if not app.character_img_b_path else ""
                                        font_size: '11sp'
                                        color: (0.8, 0.7, 0.5, 1)
                                        pos_hint: {'center_x': 0.5, 'center_y': 0.5}

                        # 🌟 केवल एक ही रीसेट बटन (इमेज A और B को हटाने के लिए - डेटा सुरक्षित)
                        AnchorLayout:
                            anchor_x: 'center'
                            anchor_y: 'center'
                            size_hint: (1, None)
                            height: dp(36)

                            Button:
                                text: "🔄 Reset Character A & B Images"
                                size_hint: (None, 1)
                                width: dp(230)
                                font_size: '11.5sp'
                                bold: True
                                background_normal: ''
                                background_color: (0.85, 0.35, 0.15, 1)
                                color: (1, 1, 1, 1)
                                on_release: app.reset_card_images()

                        # 🌟 DUAL AUDIO: AUDIO A & AUDIO B
                        # AUDIO A
                        BoxLayout:
                            orientation: 'horizontal'
                            size_hint: (1, None)
                            height: dp(42)
                            spacing: dp(8)

                            Label:
                                text: "AUDIO A"
                                font_size: '12sp'
                                bold: True
                                size_hint_x: None
                                width: dp(75)
                                color: (0.0, 0.88, 1.0, 1)

                            TextInput:
                                id: audio_a_field
                                text: app.audio_a_path
                                hint_text: "1st Dialogue (A)..."
                                size_hint: (1, 1)
                                readonly: True
                                background_color: (0.08, 0.10, 0.15, 1)
                                foreground_color: (1, 1, 1, 1)
                                padding: [dp(10), dp(11)]

                            Button:
                                text: "Browse"
                                size_hint: (None, 1)
                                width: dp(65)
                                bold: True
                                background_normal: ''
                                background_color: (0.12, 0.48, 0.88, 1)
                                on_release: app.open_media_selector('audio_a', is_video=False)

                            Button:
                                text: "Del"
                                size_hint: (None, 1)
                                width: dp(42)
                                bold: True
                                background_normal: ''
                                background_color: (0.88, 0.2, 0.2, 1)
                                on_release: app.delete_audio_a()

                        # AUDIO B
                        BoxLayout:
                            orientation: 'horizontal'
                            size_hint: (1, None)
                            height: dp(42)
                            spacing: dp(8)

                            Label:
                                text: "AUDIO B"
                                font_size: '12sp'
                                bold: True
                                size_hint_x: None
                                width: dp(75)
                                color: (1.0, 0.9, 0.0, 1)

                            TextInput:
                                id: audio_b_field
                                text: app.audio_b_path
                                hint_text: "2nd Dialogue (B)..."
                                size_hint: (1, 1)
                                readonly: True
                                background_color: (0.08, 0.10, 0.15, 1)
                                foreground_color: (1, 1, 1, 1)
                                padding: [dp(10), dp(11)]

                            Button:
                                text: "Browse"
                                size_hint: (None, 1)
                                width: dp(65)
                                bold: True
                                background_normal: ''
                                background_color: (0.9, 0.55, 0.0, 1)
                                on_release: app.open_media_selector('audio_b', is_video=False)

                            Button:
                                text: "Del"
                                size_hint: (None, 1)
                                width: dp(42)
                                bold: True
                                background_normal: ''
                                background_color: (0.88, 0.2, 0.2, 1)
                                on_release: app.delete_audio_b()

                        # STORY / TITLE
                        BoxLayout:
                            orientation: 'horizontal'
                            size_hint: (1, None)
                            height: dp(42)
                            spacing: dp(8)

                            Label:
                                text: "TITLE"
                                font_size: '12sp'
                                bold: True
                                size_hint_x: None
                                width: dp(75)
                                color: (0.0, 0.88, 1.0, 1)

                            TextInput:
                                id: name_edit_input
                                text: app.character_name
                                hint_text: "Roleplay Scene Title..."
                                size_hint: (1, 1)
                                multiline: False
                                background_color: (0.08, 0.10, 0.15, 1)
                                foreground_color: (1, 1, 1, 1)
                                padding: [dp(10), dp(11)]
                                on_text: app.character_name = self.text

                        # 🌟 सबसे नीचे कॉमिक्स का पोस्टर (Front Cover Image) स्क्रीन
                        Label:
                            text: "[b][color=00e5ff]COMIC POSTER (बाहरी फ्रंट कवर इमेज)[/color][/b]"
                            markup: True
                            font_size: '12sp'
                            size_hint_y: None
                            height: dp(22)
                            halign: 'left'

                        BoxLayout:
                            orientation: 'vertical'
                            size_hint: (1, None)
                            height: dp(175)
                            padding: dp(6)
                            canvas.before:
                                Color:
                                    rgba: (0.06, 0.08, 0.12, 1)
                                RoundedRectangle:
                                    pos: self.pos
                                    size: self.size
                                    radius: [dp(10)]
                                Color:
                                    rgba: (0.0, 0.88, 1.0, 0.8)
                                Line:
                                    rounded_rectangle: (self.x, self.y, self.width, self.height, dp(10))
                                    width: dp(1.3)

                            PosterImageButton:
                                size_hint: (1, 1)
                                AsyncImage:
                                    source: app.poster_img_path
                                    opacity: 1 if app.poster_img_path else 0
                                    allow_stretch: True
                                    keep_ratio: True
                                    pos_hint: {'center_x': 0.5, 'center_y': 0.5}
                                Label:
                                    text: "Tap to Select Poster Image (Front Cover)\\n[size=10.5sp][color=ffea00]यह एक बार सेव करने पर बाहर कार्ड में फिक्स रहेगा[/color][/size]"
                                    markup: True
                                    font_size: '11sp'
                                    color: (0.6, 0.7, 0.85, 1)
                                    halign: 'center'
                                    pos_hint: {'center_x': 0.5, 'center_y': 0.5}

                        AnchorLayout:
                            anchor_x: 'center'
                            anchor_y: 'center'
                            size_hint: (1, None)
                            height: dp(65)

                            Button:
                                text: "➕ SAVE & ADD TO ROLEPLAY"
                                size_hint: (None, None)
                                width: dp(260)
                                height: dp(48)
                                bold: True
                                font_size: '13.5sp'
                                background_normal: ''
                                background_color: (0.0, 0.85, 0.45, 1)
                                color: (0, 0, 0, 1)
                                on_release: app.save_edit_screen()

            # 🌟 1. बैक बटन फिक्स: अब सीधे एडिट/प्ले वाले पैनल (character_screen) पर जाएगा
            Button:
                text: "< Back"
                size_hint: (None, None)
                width: dp(65)
                height: dp(34)
                font_size: '12sp'
                bold: True
                background_normal: ''
                background_color: (0.0, 0.88, 1.0, 0.2)
                color: (0.0, 0.88, 1.0, 1)
                pos_hint: {'x': 0.02, 'top': 0.98}
                on_release: app.switch_to_character_screen()

            BoxLayout:
                orientation: 'horizontal'
                size_hint: (None, None)
                width: dp(175)
                height: dp(34)
                spacing: dp(8)
                pos_hint: {'right': 0.98, 'top': 0.98}

                Button:
                    text: "📖 Chapter"
                    bold: True
                    font_size: '11sp'
                    background_normal: ''
                    background_color: (0.9, 0.55, 0.0, 1)
                    on_release: app.open_chapter_popup()

                Button:
                    text: "Data"
                    bold: True
                    font_size: '11sp'
                    background_normal: ''
                    background_color: (0.12, 0.48, 0.88, 1)
                    on_release: app.open_card_data_popup()
'''

class CharacterCardWidget(BoxLayout):
    card_index = NumericProperty(0)
    card_id_str = StringProperty("1")
    char_name = StringProperty("")
    char_roll = StringProperty("")
    poster_path = StringProperty("")
    img_path = StringProperty("")
    img_path_b = StringProperty("")

class BlankKoraApp(App):
    character_img_a_path = StringProperty("")
    character_img_b_path = StringProperty("")
    poster_img_path = StringProperty("")
    audio_a_path = StringProperty("")
    audio_b_path = StringProperty("")
    
    character_name = StringProperty("")
    character_rollplay = StringProperty("")
    
    current_selected_chapter = StringProperty("Chapter 1")
    active_edit_card_index = NumericProperty(1)
    current_active_card_str = StringProperty("1")
    
    card_names = DictProperty({})
    card_rolls = DictProperty({})
    card_posters = DictProperty({})
    card_imgs = DictProperty({})
    card_imgs_b = DictProperty({})
    card_chapters = DictProperty({})

    def build(self):
        try:
            os.makedirs("playground", exist_ok=True)
            for i in range(1, 41):
                self.card_names[i] = ""
                self.card_rolls[i] = ""
                self.card_posters[i] = ""
                self.card_imgs[i] = ""
                self.card_imgs_b[i] = ""
                self.card_chapters[i] = "Chapter 1"
            
            self.load_commands_from_json()
            self.start_local_http_server()
        except Exception as e:
            self.toast(f"Build Error: {str(e)[:30]}")
        return Builder.load_string(KV)

    # 🌟 2. ऑटो-हटने वाला नोटिफिकेशन: 1.2 सेकंड में अपने-आप बंद हो जाएगा
    def toast(self, msg):
        try:
            box = BoxLayout(padding=dp(8))
            box.add_widget(Label(text=f"[b]{msg}[/b]", markup=True, halign='center', font_size='11sp', color=(0.0, 0.88, 1.0, 1)))
            pop = Popup(title="Kora Alert", content=box, size_hint=(0.75, 0.22), auto_dismiss=True)
            pop.open()
            # 1.2 सेकंड बाद ऑटोमैटिक बंद
            Clock.schedule_once(lambda dt: pop.dismiss(), 1.2)
        except Exception as ex:
            print(f"Toast failed: {ex}")

    def reset_card_images(self):
        try:
            card_num = self.active_edit_card_index
            self.character_img_a_path = ""
            self.character_img_b_path = ""
            self.toast(f"Images A & B Cleared! (Data Safe)")
        except Exception as e:
            self.toast(f"Reset Error: {str(e)[:30]}")

    def open_chapter_popup(self):
        try:
            card_num = self.active_edit_card_index
            main_box = BoxLayout(orientation='vertical', spacing=dp(10), padding=dp(10))
            
            lbl_title = Label(
                text=f"[b][color=00e5ff]CARD {card_num} CHAPTERS (1 - 20)[/color][/b]",
                markup=True, size_hint_y=None, height=dp(30), font_size='13sp'
            )
            main_box.add_widget(lbl_title)

            scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False)
            grid = GridLayout(cols=2, spacing=dp(8), size_hint_y=None, padding=[dp(4), dp(4)])
            grid.bind(minimum_height=grid.setter('height'))

            current_ch = self.card_chapters.get(card_num, "Chapter 1")

            for i in range(1, 21):
                ch_name = f"Chapter {i}"
                is_curr = (ch_name == current_ch)
                btn = Button(
                    text=f"📖 {ch_name}",
                    size_hint_y=None, height=dp(44),
                    font_size='12sp', bold=True,
                    background_normal='',
                    background_color=(0.0, 0.88, 0.45, 1) if is_curr else (0.1, 0.16, 0.24, 1),
                    color=(0, 0, 0, 1) if is_curr else (1, 1, 1, 1)
                )
                btn.bind(on_release=lambda instance, c=ch_name: self.select_chapter_action(c))
                grid.add_widget(btn)

            scroll.add_widget(grid)
            main_box.add_widget(scroll)

            btn_play = Button(
                text=f"▶ PLAY CARD {card_num} ({current_ch})",
                size_hint=(1, None), height=dp(46),
                bold=True, font_size='13sp',
                background_normal='',
                background_color=(0.95, 0.55, 0.0, 1), color=(1, 1, 1, 1)
            )
            btn_play.bind(on_release=lambda x: self.switch_to_chat_screen(card_index=card_num))
            main_box.add_widget(btn_play)

            self.ch_popup = Popup(
                title=f"Card {card_num} Chapters",
                content=main_box,
                size_hint=(0.88, 0.75),
                auto_dismiss=True
            )
            self.ch_popup.open()
        except Exception as e:
            self.toast(f"Chapter Popup Error: {str(e)[:30]}")

    def select_chapter_action(self, ch_name):
        card_num = self.active_edit_card_index
        self.card_chapters[card_num] = ch_name
        self.current_selected_chapter = ch_name
        if hasattr(self, 'ch_popup'):
            self.ch_popup.dismiss()
        self.toast(f"{ch_name} Selected!")

    def start_local_http_server(self):
        app_instance = self

        class ComicHandler(http.server.SimpleHTTPRequestHandler):
            def end_headers(self):
                self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0')
                self.send_header('Pragma', 'no-cache')
                self.send_header('Expires', '0')
                super().end_headers()

            def do_GET(self):
                if self.path.startswith('/delete_page'):
                    try:
                        query = urllib.parse.urlparse(self.path).query
                        params = urllib.parse.parse_qs(query)
                        target_id = params.get('id', [''])[0]

                        if hasattr(app_instance, 'user_data_dir') and platform == 'android':
                            pg_dir = os.path.join(app_instance.user_data_dir, "playground")
                        else:
                            pg_dir = os.path.abspath("playground")

                        json_path = os.path.join(pg_dir, "commands.json")
                        if os.path.exists(json_path):
                            with open(json_path, "r", encoding="utf-8") as f:
                                data = json.load(f)

                            if "comic_pages" in data:
                                data["comic_pages"] = [p for p in data["comic_pages"] if str(p.get("id", "")) != str(target_id)]

                            with open(json_path, "w", encoding="utf-8") as f:
                                json.dump(data, f, indent=4, ensure_ascii=False)

                        self.send_response(200)
                        self.send_header('Content-Type', 'application/json')
                        self.send_header('Access-Control-Allow-Origin', '*')
                        self.end_headers()
                        self.wfile.write(b'{"success": true}')
                        return
                    except Exception as e:
                        self.send_response(500)
                        self.end_headers()
                        self.wfile.write(b'{"success": false}')
                        return

                return super().do_GET()

        def run_server():
            try:
                PORT = 8000
                if hasattr(self, 'user_data_dir') and platform == 'android':
                    playground_dir = os.path.join(self.user_data_dir, "playground")
                else:
                    playground_dir = os.path.abspath("playground")
                
                os.makedirs(playground_dir, exist_ok=True)
                
                index_path = os.path.join(playground_dir, "index.html")
                with open(index_path, "w", encoding="utf-8") as f:
                    f.write("""<!DOCTYPE html>
<html lang="hi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0, user-scalable=yes">
    <title>Kora Cinematic Roleplay Player</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            background-color: #030508;
            color: #fff;
            font-family: 'Arial Black', sans-serif;
            overflow-x: hidden;
            overflow-y: auto;
            -webkit-overflow-scrolling: touch;
        }

        .top-fixed-bar {
            position: fixed;
            top: 0;
            left: 0;
            width: 100vw;
            height: 52px;
            background: rgba(4, 7, 12, 0.95);
            backdrop-filter: blur(10px);
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0 8px;
            z-index: 9999;
            border-bottom: 2px solid #00e5ff;
        }

        .card-badge-info {
            background: #00e5ff;
            color: #000;
            font-size: 11px;
            font-weight: 900;
            padding: 3px 6px;
            border-radius: 4px;
        }

        .chapter-badge-select {
            background: #ffea00;
            color: #000;
            font-size: 11px;
            font-weight: 900;
            padding: 4px 6px;
            border-radius: 6px;
            border: none;
            max-width: 95px;
        }

        /* 🌟 3. नया COLOR बटन */
        .bar-btn-color {
            background: linear-gradient(135deg, #ff4081, #00e5ff);
            color: #000;
            border: none;
            padding: 6px 10px;
            font-size: 11px;
            font-weight: 900;
            border-radius: 6px;
            cursor: pointer;
            box-shadow: 0 0 10px rgba(255, 64, 129, 0.4);
        }

        .btn-play-all {
            background: #00e5ff;
            color: #000;
            border: none;
            padding: 6px 11px;
            font-size: 11px;
            font-weight: 900;
            border-radius: 6px;
            cursor: pointer;
            box-shadow: 0 0 10px rgba(0, 229, 255, 0.5);
            transition: all 0.2s ease;
        }
        .btn-play-all.playing-state {
            background: #ff3344;
            color: #fff;
            box-shadow: 0 0 12px rgba(255, 51, 68, 0.7);
        }

        .roleplay-feed {
            width: 100vw;
            max-width: 520px;
            margin: 0 auto;
            padding: 58px 0 80px 0;
            display: flex;
            flex-direction: column;
            gap: 22px;
        }

        .scene-container {
            width: 100%;
            position: relative;
            background: #000;
            margin: 0;
            padding: 0;
            display: flex;
            flex-direction: column;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 6px 22px rgba(0, 0, 0, 0.9);
            scroll-margin-top: 60px;
        }

        .big-screen-stage {
            position: relative;
            width: 100%;
            max-width: 520px;
            margin: 0 auto;
            aspect-ratio: 4 / 5;
            max-height: calc(100vh - 125px);
            background: #000;
            display: flex;
            overflow: hidden;
            border-bottom: 2px solid #00e5ff;
            transition: aspect-ratio 0.4s cubic-bezier(0.2, 0.8, 0.2, 1);
        }

        .character-half {
            position: relative;
            height: 100%;
            flex: 1 1 50%;
            width: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            background: #05080e;
            overflow: hidden;
            transition: flex 0.5s cubic-bezier(0.2, 0.8, 0.2, 1), 
                        width 0.5s cubic-bezier(0.2, 0.8, 0.2, 1), 
                        opacity 0.35s ease;
        }

        .character-half img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
            transition: transform 0.5s ease;
        }

        .character-half.fullscreen-active {
            flex: 1 1 100% !important;
            width: 100% !important;
            opacity: 1 !important;
            z-index: 5;
        }
        .character-half.fullscreen-active img {
            object-fit: contain !important;
            background: #000;
            transform: scale(1.0);
        }

        .character-half.hidden-inactive {
            flex: 0 0 0% !important;
            width: 0% !important;
            opacity: 0 !important;
            pointer-events: none;
            overflow: hidden;
        }

        .mic-badge {
            position: absolute;
            top: 14px;
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 11px;
            font-weight: 900;
            letter-spacing: 0.5px;
            display: flex;
            align-items: center;
            gap: 6px;
            z-index: 20;
            opacity: 0.6;
            transition: all 0.3s ease;
            box-shadow: 0 4px 12px rgba(0,0,0,0.8);
        }

        .mic-a {
            left: 12px;
            background: rgba(0, 229, 255, 0.25);
            border: 1.5px solid #00e5ff;
            color: #00e5ff;
        }

        .mic-b {
            right: 12px;
            background: rgba(255, 234, 0, 0.25);
            border: 1.5px solid #ffea00;
            color: #ffea00;
        }

        .mic-badge.active-mic {
            opacity: 1 !important;
            transform: scale(1.12);
            box-shadow: 0 0 16px currentColor;
            animation: pulseGlow 1.2s infinite alternate;
        }

        .mic-badge.hidden-mic {
            opacity: 0 !important;
            transform: scale(0.85);
            pointer-events: none;
        }

        @keyframes pulseGlow {
            from { transform: scale(1.08); box-shadow: 0 0 10px currentColor; }
            to { transform: scale(1.16); box-shadow: 0 0 20px currentColor; }
        }

        .ratio-tag {
            position: absolute;
            bottom: 10px;
            right: 12px;
            background: rgba(0, 0, 0, 0.65);
            color: #00e5ff;
            font-size: 10px;
            font-weight: 900;
            padding: 3px 8px;
            border-radius: 4px;
            border: 1px solid rgba(0, 229, 255, 0.4);
            z-index: 25;
            pointer-events: none;
            backdrop-filter: blur(4px);
        }

        .scene-del-bar {
            width: 100%;
            background: #080d16;
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 8px 12px;
            border-bottom: 2px solid #000;
        }

        .scene-title-tag {
            color: #00e5ff;
            font-size: 11.5px;
            font-weight: 900;
        }

        .btn-scene-play {
            background: #ffea00;
            color: #000;
            border: none;
            padding: 5px 12px;
            border-radius: 4px;
            font-weight: 900;
            font-size: 11px;
            cursor: pointer;
        }

        .btn-scene-del {
            background: #e61919;
            color: #fff;
            border: none;
            padding: 5px 10px;
            border-radius: 4px;
            font-weight: 900;
            font-size: 11px;
            cursor: pointer;
        }

        /* 🌟 सिर्फ FAIR और PINK के लिए सिंपल कलर स्टूडियो मॉडल */
        .color-overlay {
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100vw;
            height: 100vh;
            background: rgba(0, 0, 0, 0.7);
            backdrop-filter: blur(6px);
            z-index: 100000;
            justify-content: center;
            align-items: center;
            padding: 16px;
        }

        .color-modal-box {
            width: 100%;
            max-width: 380px;
            background: #0b111a;
            border: 2px solid #00e5ff;
            border-radius: 14px;
            padding: 16px;
            display: flex;
            flex-direction: column;
            gap: 16px;
            box-shadow: 0 10px 30px rgba(0, 229, 255, 0.3);
        }

        .color-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1.5px solid rgba(0, 229, 255, 0.3);
            padding-bottom: 8px;
        }
        .color-header h3 {
            color: #00e5ff;
            font-size: 15px;
        }
        .btn-close-color {
            background: #e61919;
            color: #fff;
            border: none;
            border-radius: 4px;
            width: 26px;
            height: 26px;
            font-weight: bold;
            cursor: pointer;
        }

        .color-row {
            display: flex;
            flex-direction: column;
            gap: 6px;
        }
        .color-label-box {
            display: flex;
            justify-content: space-between;
            font-size: 12px;
            color: #d0e0f0;
        }
        .color-badge {
            color: #ffea00;
            font-weight: bold;
        }
        .color-slider {
            -webkit-appearance: none;
            width: 100%;
            height: 8px;
            border-radius: 4px;
            background: #19263a;
            outline: none;
        }
        .color-slider::-webkit-slider-thumb {
            -webkit-appearance: none;
            width: 22px;
            height: 22px;
            border-radius: 50%;
            background: #00e5ff;
            cursor: pointer;
            box-shadow: 0 0 10px #00e5ff;
        }

        .color-footer {
            display: flex;
            gap: 10px;
            margin-top: 6px;
        }
        .btn-color-act {
            flex: 1;
            padding: 8px;
            border-radius: 6px;
            font-weight: 900;
            font-size: 12px;
            cursor: pointer;
            border: none;
        }
        .btn-c-reset { background: #444; color: #fff; }
        .btn-c-save { background: #00e5ff; color: #000; }

        .empty-placeholder {
            margin: 60px auto;
            text-align: center;
            padding: 30px;
            border: 2px dashed #00e5ff;
            border-radius: 12px;
            max-width: 380px;
            color: #00e5ff;
            font-size: 15px;
        }
    </style>
</head>
<body>

    <div class="top-fixed-bar">
        <span class="card-badge-info" id="cardBadgeDisplay">CARD 1</span>
        
        <select class="chapter-badge-select" id="chapterSelector" onchange="switchChapter(this.value)">
        </select>

        <!-- 🌟 3. नया COLOR बटन -->
        <button class="bar-btn-color" onclick="toggleColorModal()">🎨 COLOR</button>

        <button class="btn-play-all" id="btnPlayAll" onclick="toggleContinuousRoleplay()">▶ PLAY FULL STORY</button>
    </div>

    <!-- 🌟 SVG फ़िल्टर (Fairness & Pink Tone) -->
    <svg style="position: absolute; width: 0; height: 0; overflow: hidden;" aria-hidden="true">
        <defs>
            <filter id="koraSkinFilter" color-interpolation-filters="sRGB">
                <feColorMatrix id="koraSkinMatrix" type="matrix"
                    values="1 0 0 0 0
                            0 1 0 0 0
                            0 0 1 0 0
                            0 0 0 1 0" />
            </filter>
        </defs>
    </svg>

    <!-- 🌟 COLOR MODAL (सिर्फ FAIR और PINK) -->
    <div id="colorOverlay" class="color-overlay">
        <div class="color-modal-box">
            <div class="color-header">
                <h3>🎨 SKIN COLOR ADJUST</h3>
                <button class="btn-close-color" onclick="toggleColorModal()">✕</button>
            </div>
            
            <!-- 1. FAIR SLIDER (गोरा करने का) -->
            <div class="color-row">
                <div class="color-label-box">
                    <span>✨ फेयर (Fair / गोरा करें)</span>
                    <span id="lblFair" class="color-badge">0%</span>
                </div>
                <input type="range" min="0" max="100" value="0" class="color-slider" id="rngFair" oninput="applySkinTuning()">
            </div>

            <!-- 2. PINK SLIDER (गुलाबी टोन) -->
            <div class="color-row">
                <div class="color-label-box">
                    <span>🌸 पिंक इफ़ेक्ट (Pink Tone)</span>
                    <span id="lblPink" class="color-badge">0%</span>
                </div>
                <input type="range" min="0" max="100" value="0" class="color-slider" id="rngPink" oninput="applySkinTuning()">
            </div>

            <div class="color-footer">
                <button class="btn-color-act btn-c-reset" onclick="resetSkinTuning()">🔄 RESET</button>
                <button class="btn-color-act btn-c-save" onclick="saveSkinTuning()">💾 OK</button>
            </div>
        </div>
    </div>

    <div class="roleplay-feed" id="roleplayFeed">
        <div class="empty-placeholder">⚡ Loading Roleplay Scenes...</div>
    </div>

    <!-- ऑडियो प्लेयर -->
    <audio id="audioPlayerA" preload="auto"></audio>
    <audio id="audioPlayerB" preload="auto"></audio>

    <script>
        let allPages = [];
        let activeCard = "1";
        let activeChapter = "Chapter 1";
        let isPlayingStory = false;
        let currentStoryIndex = 0;

        // ================================================================
        // 🌟 3. सिर्फ FAIR और PINK ट्यूनिंग लॉजिक
        // ================================================================
        function toggleColorModal() {
            let modal = document.getElementById('colorOverlay');
            modal.style.display = (modal.style.display === 'flex') ? 'none' : 'flex';
        }

        function applySkinTuning() {
            let fair = parseFloat(document.getElementById('rngFair').value);
            let pink = parseFloat(document.getElementById('rngPink').value);

            document.getElementById('lblFair').innerText = fair + '%';
            document.getElementById('lblPink').innerText = pink + '%';

            // 1. गोरा करने का फॉर्मूला (Brightness & Soft Glow)
            let brightness = 100 + (fair * 0.55); // 100% to 155%
            let contrast = 100 - (fair * 0.08);   // सॉफ्ट स्किन टोन

            // 2. पिंक टोन फॉर्मूला (Red & Blue boost, Green balance)
            let p = pink / 100;
            let rMult = (1 + p * 0.22).toFixed(3);
            let gMult = (1 - p * 0.07).toFixed(3);
            let bMult = (1 + p * 0.16).toFixed(3);

            let rOff = (p * 0.045).toFixed(3);
            let gOff = (-p * 0.015).toFixed(3);
            let bOff = (p * 0.045).toFixed(3);

            let matrixValues = `
                ${rMult} 0 0 0 ${rOff}
                0 ${gMult} 0 0 ${gOff}
                0 0 ${bMult} 0 ${bOff}
                0 0 0 1 0
            `.trim();
            document.getElementById('koraSkinMatrix').setAttribute('values', matrixValues);

            let cssFilter = `brightness(${brightness}%) contrast(${contrast}%) url(#koraSkinFilter)`;

            let images = document.querySelectorAll('.character-half img');
            images.forEach(img => {
                img.style.filter = cssFilter;
                img.style.webkitFilter = cssFilter;
            });
        }

        function resetSkinTuning() {
            document.getElementById('rngFair').value = 0;
            document.getElementById('rngPink').value = 0;
            localStorage.removeItem('kora_skin_tuning');
            applySkinTuning();
        }

        function saveSkinTuning() {
            let data = {
                fair: document.getElementById('rngFair').value,
                pink: document.getElementById('rngPink').value
            };
            localStorage.setItem('kora_skin_tuning', JSON.stringify(data));
            toggleColorModal();
        }

        function loadSkinTuning() {
            let saved = localStorage.getItem('kora_skin_tuning');
            if (saved) {
                try {
                    let d = JSON.parse(saved);
                    document.getElementById('rngFair').value = d.fair || 0;
                    document.getElementById('rngPink').value = d.pink || 0;
                } catch(e) {}
            }
            applySkinTuning();
        }

        const RATIO_PRESETS = [
            { name: "1:1",  ratio: 1.0 },
            { name: "4:3",  ratio: 4 / 3 },
            { name: "3:4",  ratio: 3 / 4 },
            { name: "16:9", ratio: 16 / 9 },
            { name: "9:16", ratio: 9 / 16 },
            { name: "3:2",  ratio: 3 / 2 },
            { name: "2:3",  ratio: 2 / 3 }
        ];

        function detectBestRatio(width, height) {
            if (!width || !height) return "AUTO";
            let current = width / height;
            let best = RATIO_PRESETS[0];
            let minDiff = Math.abs(current - best.ratio);
            for (let p of RATIO_PRESETS) {
                let diff = Math.abs(current - p.ratio);
                if (diff < minDiff) {
                    minDiff = diff;
                    best = p;
                }
            }
            if (minDiff < 0.08) {
                return best.name;
            }
            return `${width}:${height}`;
        }

        function setupImageRatio(img, sceneId, charType) {
            if (!img || !img.naturalWidth || !img.naturalHeight) return;
            let w = img.naturalWidth;
            let h = img.naturalHeight;
            let ratioStr = `${w} / ${h}`;
            let preset = detectBestRatio(w, h);

            img.setAttribute('data-ratio', ratioStr);
            img.setAttribute('data-preset', preset);

            let stage = document.getElementById('stage_' + sceneId);
            if (stage && !stage.getAttribute('data-init-ratio')) {
                stage.setAttribute('data-init-ratio', (h > w ? '4 / 5' : ratioStr));
            }
        }

        function centerElementInView(elem) {
            if (!elem) return;
            const topBarHeight = 56;
            const rect = elem.getBoundingClientRect();
            const elemHeight = rect.height;
            const windowHeight = window.innerHeight;
            const availableHeight = windowHeight - topBarHeight;
            
            const currentScrollY = window.pageYOffset || document.documentElement.scrollTop;
            const elemTopDoc = rect.top + currentScrollY;
            const targetScrollY = elemTopDoc - topBarHeight - ((availableHeight - elemHeight) / 2);

            window.scrollTo({
                top: Math.max(0, targetScrollY),
                behavior: 'smooth'
            });
        }

        async function deleteSinglePage(pageId) {
            if (!confirm("क्या आप इस सीन को डिलीट करना चाहते हैं?")) return;
            try {
                let res = await fetch('/delete_page?id=' + pageId);
                let result = await res.json();
                if (result.success) {
                    let elem = document.getElementById('scene_' + pageId);
                    if (elem) elem.remove();
                    if (document.querySelectorAll('.scene-container').length === 0) {
                        currentStoryIndex = 0;
                        renderScenes();
                    }
                }
            } catch(e) {
                alert("Error deleting scene: " + e);
            }
        }

        function initChapterDropdown() {
            let sel = document.getElementById('chapterSelector');
            sel.innerHTML = '';
            for(let i=1; i<=20; i++) {
                let opt = document.createElement('option');
                opt.value = `Chapter ${i}`;
                opt.innerText = `📖 Chapter ${i}`;
                if(`Chapter ${i}` === activeChapter) opt.selected = true;
                sel.appendChild(opt);
            }
        }

        function switchChapter(ch) {
            activeChapter = ch;
            currentStoryIndex = 0;
            if (isPlayingStory) stopStoryPlayback();
            renderScenes();
        }

        function renderScenes() {
            let container = document.getElementById('roleplayFeed');
            document.getElementById('cardBadgeDisplay').innerText = `CARD ${activeCard}`;

            let pages = allPages.filter(p => {
                let pCard = String(p.card_index || '1');
                let pChap = p.chapter || 'Chapter 1';
                return (pCard === String(activeCard)) && (pChap === activeChapter);
            });

            if(pages.length === 0) {
                container.innerHTML = `
                    <div class="empty-placeholder">
                        📖 NO ROLEPLAY SCENES IN CARD ${activeCard} - ${activeChapter} YET!<br><br>
                        Add Character A & B images and audio, then tap <b>SAVE & ADD TO ROLEPLAY</b>!
                    </div>
                `;
                return;
            }

            let html = '';
            pages.forEach((p, idx) => {
                let imgA = p.avatar_a ? `<img src="${p.avatar_a}?t=${p.timestamp}" onload="setupImageRatio(this, '${p.id}', 'A')">` : `<div style="color:#666;font-size:11px;">NO IMAGE A</div>`;
                let imgB = p.avatar_b ? `<img src="${p.avatar_b}?t=${p.timestamp}" onload="setupImageRatio(this, '${p.id}', 'B')">` : `<div style="color:#666;font-size:11px;">NO IMAGE B</div>`;

                html += `
                    <div class="scene-container" id="scene_${p.id}">
                        <div class="big-screen-stage" id="stage_${p.id}">
                            <div class="mic-badge mic-a" id="micA_${p.id}">🎤 A SPEAKING</div>

                            <div class="character-half" id="charA_${p.id}">
                                ${imgA}
                            </div>

                            <div class="character-half" id="charB_${p.id}">
                                ${imgB}
                            </div>

                            <div class="mic-badge mic-b" id="micB_${p.id}">B SPEAKING 🎤</div>

                            <div class="ratio-tag" id="ratioTag_${p.id}">AUTO RATIO</div>
                        </div>

                        <div class="scene-del-bar">
                            <span class="scene-title-tag">SCENE #${idx + 1} • ${p.name || 'Story'}</span>
                            <div style="display:flex;gap:8px;">
                                <button class="btn-scene-play" onclick="playSingleSceneManual(${idx}, '${p.id}', '${p.audio_a}', '${p.audio_b}')">▶ PLAY SCENE</button>
                                <button class="btn-scene-del" onclick="deleteSinglePage('${p.id}')">🗑 DELETE</button>
                            </div>
                        </div>
                    </div>
                `;
            });

            container.innerHTML = html;
            loadSkinTuning();
        }

        function playSingleSceneManual(index, sceneId, audioA, audioB) {
            currentStoryIndex = index;
            playSingleScene(sceneId, audioA, audioB);
        }

        function playSingleScene(sceneId, audioA, audioB) {
            return new Promise((resolve) => {
                let hasFinished = false;

                let playerA = document.getElementById('audioPlayerA');
                let playerB = document.getElementById('audioPlayerB');
                
                let stage = document.getElementById('stage_' + sceneId);
                let micA = document.getElementById('micA_' + sceneId);
                let micB = document.getElementById('micB_' + sceneId);
                let charA = document.getElementById('charA_' + sceneId);
                let charB = document.getElementById('charB_' + sceneId);
                let ratioTag = document.getElementById('ratioTag_' + sceneId);

                let imgA = charA ? charA.querySelector('img') : null;
                let imgB = charB ? charB.querySelector('img') : null;

                let sceneElem = document.getElementById('scene_' + sceneId);
                centerElementInView(sceneElem);

                let initialRatio = (stage && stage.getAttribute('data-init-ratio')) || '4 / 5';

                function resetToPartition() {
                    try {
                        playerA.pause();
                        playerB.pause();
                    } catch(e) {}

                    if (stage) stage.style.aspectRatio = initialRatio;
                    if (ratioTag) ratioTag.innerText = 'SPLIT VIEW';
                    if (charA) charA.classList.remove('fullscreen-active', 'hidden-inactive');
                    if (charB) charB.classList.remove('fullscreen-active', 'hidden-inactive');
                    if (micA) micA.classList.remove('active-mic', 'hidden-mic');
                    if (micB) micB.classList.remove('active-mic', 'hidden-mic');
                }

                function finishScene() {
                    if (hasFinished) return;
                    hasFinished = true;
                    resetToPartition();
                    resolve();
                }

                function step2_playB() {
                    if (hasFinished) return;

                    let hasAudioB = (audioB && audioB.trim() !== "" && audioB !== "undefined" && audioB !== "null");

                    if (hasAudioB) {
                        if (imgB && imgB.getAttribute('data-ratio')) {
                            stage.style.aspectRatio = imgB.getAttribute('data-ratio');
                            if (ratioTag) ratioTag.innerText = 'RATIO: ' + (imgB.getAttribute('data-preset') || 'B');
                            setTimeout(() => centerElementInView(sceneElem), 50);
                        }

                        if (charA) {
                            charA.classList.remove('fullscreen-active');
                            charA.classList.add('hidden-inactive');
                        }
                        if (charB) {
                            charB.classList.remove('hidden-inactive');
                            charB.classList.add('fullscreen-active');
                        }

                        if (micA) {
                            micA.classList.remove('active-mic');
                            micA.classList.add('hidden-mic');
                        }
                        if (micB) {
                            micB.classList.remove('hidden-mic');
                            micB.classList.add('active-mic');
                        }

                        try {
                            playerB.pause();
                            playerB.currentTime = 0;
                        } catch(e) {}

                        playerB.src = audioB;

                        let bTimeout = null;

                        playerB.onloadedmetadata = () => {
                            let dur = (playerB.duration && !isNaN(playerB.duration)) ? (playerB.duration * 1000) + 1200 : 7000;
                            bTimeout = setTimeout(() => {
                                finishScene();
                            }, dur);
                        };

                        playerB.onended = () => {
                            if (bTimeout) clearTimeout(bTimeout);
                            finishScene();
                        };

                        playerB.onerror = () => {
                            if (bTimeout) clearTimeout(bTimeout);
                            finishScene();
                        };

                        playerB.play().catch(e => {
                            if (bTimeout) clearTimeout(bTimeout);
                            finishScene();
                        });
                    } else {
                        let hasAudioA = (audioA && audioA.trim() !== "" && audioA !== "undefined" && audioA !== "null");
                        if (!hasAudioA) {
                            setTimeout(finishScene, 2000);
                        } else {
                            finishScene();
                        }
                    }
                }

                let hasAudioA = (audioA && audioA.trim() !== "" && audioA !== "undefined" && audioA !== "null");

                if (hasAudioA) {
                    if (imgA && imgA.getAttribute('data-ratio')) {
                        stage.style.aspectRatio = imgA.getAttribute('data-ratio');
                        if (ratioTag) ratioTag.innerText = 'RATIO: ' + (imgA.getAttribute('data-preset') || 'A');
                        setTimeout(() => centerElementInView(sceneElem), 50);
                    }

                    if (charA) {
                        charA.classList.remove('hidden-inactive');
                        charA.classList.add('fullscreen-active');
                    }
                    if (charB) {
                        charB.classList.remove('fullscreen-active');
                        charB.classList.add('hidden-inactive');
                    }

                    if (micA) {
                        micA.classList.remove('hidden-mic');
                        micA.classList.add('active-mic');
                    }
                    if (micB) {
                        micB.classList.remove('active-mic');
                        micB.classList.add('hidden-mic');
                    }

                    try {
                        playerA.pause();
                        playerA.currentTime = 0;
                    } catch(e) {}

                    playerA.src = audioA;

                    let aTimeout = null;

                    playerA.onloadedmetadata = () => {
                        let dur = (playerA.duration && !isNaN(playerA.duration)) ? (playerA.duration * 1000) + 1200 : 7000;
                        aTimeout = setTimeout(() => {
                            step2_playB();
                        }, dur);
                    };

                    playerA.onended = () => {
                        if (aTimeout) clearTimeout(aTimeout);
                        step2_playB();
                    };

                    playerA.onerror = () => {
                        if (aTimeout) clearTimeout(aTimeout);
                        step2_playB();
                    };

                    playerA.play().catch(e => {
                        if (aTimeout) clearTimeout(aTimeout);
                        step2_playB();
                    });
                } else {
                    step2_playB();
                }
            });
        }

        function stopStoryPlayback() {
            isPlayingStory = false;
            let btn = document.getElementById('btnPlayAll');
            if (btn) {
                btn.innerText = `▶ RESUME (SCENE #${currentStoryIndex + 1})`;
                btn.classList.remove('playing-state');
            }
            try {
                document.getElementById('audioPlayerA').pause();
                document.getElementById('audioPlayerB').pause();
            } catch(e) {}
        }

        async function toggleContinuousRoleplay() {
            let btn = document.getElementById('btnPlayAll');

            if (isPlayingStory) {
                stopStoryPlayback();
                return;
            }

            let pages = allPages.filter(p => {
                let pCard = String(p.card_index || '1');
                let pChap = p.chapter || 'Chapter 1';
                return (pCard === String(activeCard)) && (pChap === activeChapter);
            });

            if (pages.length === 0) {
                alert("इस चैप्टर में कोई सीन मौजूद नहीं है!");
                return;
            }

            if (currentStoryIndex >= pages.length) {
                currentStoryIndex = 0;
            }

            isPlayingStory = true;
            if (btn) {
                btn.innerText = "⏹ STOP STORY";
                btn.classList.add('playing-state');
            }

            for (let i = currentStoryIndex; i < pages.length; i++) {
                if (!isPlayingStory) break;
                currentStoryIndex = i;
                let p = pages[i];
                
                await playSingleScene(p.id, p.audio_a, p.audio_b);
                
                if (!isPlayingStory) break;
                await new Promise(r => setTimeout(r, 700));
            }

            if (currentStoryIndex >= pages.length - 1 && isPlayingStory) {
                currentStoryIndex = 0;
                isPlayingStory = false;
                if (btn) {
                    btn.innerText = "▶ PLAY FULL STORY";
                    btn.classList.remove('playing-state');
                }
            }
        }

        window.addEventListener('DOMContentLoaded', async () => {
            const urlParams = new URLSearchParams(window.location.search);
            const cardParam = urlParams.get('card');
            const chParam = urlParams.get('chapter');
            
            if(cardParam) activeCard = cardParam;
            if(chParam) activeChapter = chParam;

            initChapterDropdown();

            try {
                let res = await fetch('commands.json?t=' + Date.now(), { cache: 'no-store' });
                let data = await res.json();
                allPages = data.comic_pages || [];
                renderScenes();
            } catch(e) {
                document.getElementById('roleplayFeed').innerHTML = `<div class="empty-placeholder" style="color:red;">Error loading roleplay data!</div>`;
            }
        });
    </script>
</body>
</html>""")

                handler = lambda *args, **kwargs: ComicHandler(*args, directory=playground_dir, **kwargs)
                with socketserver.TCPServer(("127.0.0.1", PORT), handler) as httpd:
                    httpd.serve_forever()
            except Exception as e:
                print(f"HTTP Server Error: {e}")

        threading.Thread(target=run_server, daemon=True).start()

    def on_start(self):
        try:
            os.makedirs("playground", exist_ok=True)
            self.load_commands_from_json()
            self.request_android_permissions()
        except Exception as e:
            self.toast(f"OnStart Error: {str(e)[:30]}")

    def request_android_permissions(self, callback=None):
        if platform == 'android':
            try:
                from android.permissions import request_permissions, Permission
                perms = [
                    Permission.READ_EXTERNAL_STORAGE,
                    Permission.WRITE_EXTERNAL_STORAGE,
                    "android.permission.READ_MEDIA_IMAGES",
                    "android.permission.READ_MEDIA_AUDIO"
                ]
                request_permissions(perms, callback=callback if callback else lambda p, g: None)
            except Exception as e:
                print(f"Permission error: {e}")

    def delete_audio_a(self):
        self.audio_a_path = ""
        self.toast("Audio A Deleted!")

    def delete_audio_b(self):
        self.audio_b_path = ""
        self.toast("Audio B Deleted!")

    def open_setting_popup(self):
        try:
            content = BoxLayout(orientation='vertical', spacing=dp(10), padding=dp(10))
            
            btn_folder = Button(
                text="📁 Open Data Folder",
                size_hint=(1, None), height=dp(45),
                bold=True, background_normal='',
                background_color=(0.12, 0.48, 0.88, 1)
            )
            
            btn_delete = Button(
                text="🗑 Delete All Roleplay Scenes",
                size_hint=(1, None), height=dp(45),
                bold=True, background_normal='',
                background_color=(0.88, 0.2, 0.2, 1)
            )

            content.add_widget(btn_folder)
            content.add_widget(btn_delete)

            self.setting_popup = Popup(
                title="Settings & Roleplay Manager",
                content=content,
                size_hint=(0.85, 0.4),
                auto_dismiss=True
            )

            btn_folder.bind(on_release=lambda x: self.show_data_folder_contents())
            btn_delete.bind(on_release=lambda x: self.confirm_delete_all_data())

            self.setting_popup.open()
        except Exception as e:
            self.toast(f"Setting Error: {str(e)[:30]}")

    def open_card_data_popup(self):
        try:
            card_num = self.active_edit_card_index
            content = BoxLayout(orientation='vertical', spacing=dp(12), padding=dp(15))
            
            btn_data_card = Button(
                text=f"📁 View Scenes of Card {card_num}",
                size_hint=(1, None), height=dp(45),
                bold=True, background_normal='',
                background_color=(0.12, 0.48, 0.88, 1)
            )
            
            btn_delete_card = Button(
                text=f"🗑 Delete Scenes for Card {card_num}",
                size_hint=(1, None), height=dp(45),
                bold=True, background_normal='',
                background_color=(0.88, 0.2, 0.2, 1)
            )

            content.add_widget(btn_data_card)
            content.add_widget(btn_delete_card)

            self.card_data_popup = Popup(
                title=f"Card {card_num} Manager",
                content=content,
                size_hint=(0.85, 0.35),
                auto_dismiss=True
            )

            btn_data_card.bind(on_release=lambda x: self.view_card_data(card_num))
            btn_delete_card.bind(on_release=lambda x: self.confirm_delete_card_data(card_num))

            self.card_data_popup.open()
        except Exception as e:
            self.toast(f"Card Data Popup Err: {str(e)[:30]}")

    def view_card_data(self, card_num):
        try:
            ch = self.card_chapters.get(card_num, "Chapter 1")
            card_info = {
                "card_index": card_num,
                "current_chapter": ch,
                "title": self.character_name,
                "poster_image": self.poster_img_path,
                "avatar_a": self.character_img_a_path,
                "avatar_b": self.character_img_b_path,
                "audio_a": self.audio_a_path,
                "audio_b": self.audio_b_path
            }
            
            pretty_text = json.dumps(card_info, indent=4)

            if hasattr(self, 'card_data_popup'):
                self.card_data_popup.dismiss()

            content = BoxLayout(orientation='vertical', spacing=dp(10), padding=dp(10))
            scroll = ScrollView(size_hint=(1, 1))
            lbl = Label(text=pretty_text, size_hint_y=None, font_size='11sp', color=(0, 0.88, 1, 1), halign='left')
            lbl.bind(texture_size=lambda s, w: setattr(s, 'height', w[1]))
            lbl.bind(width=lambda s, w: setattr(s, 'text_size', (w, None)))
            scroll.add_widget(lbl)
            
            btn_close = Button(text="Close", size_hint=(1, None), height=dp(40), bold=True, background_color=(0.12, 0.48, 0.88, 1))
            content.add_widget(scroll)
            content.add_widget(btn_close)

            self.view_popup = Popup(title=f"Data of Card {card_num}", content=content, size_hint=(0.85, 0.65), auto_dismiss=True)
            btn_close.bind(on_release=lambda x: self.view_popup.dismiss())
            self.view_popup.open()
        except Exception as e:
            self.toast(f"View Data Err: {str(e)[:30]}")

    def confirm_delete_card_data(self, card_num):
        try:
            self.card_names[card_num] = ""
            self.card_rolls[card_num] = ""
            self.card_posters[card_num] = ""
            self.card_imgs[card_num] = ""
            self.card_imgs_b[card_num] = ""
            
            if self.active_edit_card_index == card_num:
                self.character_name = ""
                self.poster_img_path = ""
                self.character_img_a_path = ""
                self.character_img_b_path = ""
                self.audio_a_path = ""
                self.audio_b_path = ""

            if hasattr(self, 'user_data_dir') and platform == 'android':
                pg_dir = os.path.join(self.user_data_dir, "playground")
            else:
                pg_dir = os.path.abspath("playground")
                
            json_path = os.path.join(pg_dir, "commands.json")
            if os.path.exists(json_path):
                with open(json_path, "r", encoding="utf-8") as f:
                    data = json.load(f)

                if "character_cards_meta" in data and str(card_num) in data["character_cards_meta"]:
                    del data["character_cards_meta"][str(card_num)]

                if "comic_pages" in data:
                    data["comic_pages"] = [p for p in data["comic_pages"] if p.get("card_index") != int(card_num)]

                with open(json_path, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=4, ensure_ascii=False)

            if hasattr(self, 'card_data_popup'):
                self.card_data_popup.dismiss()

            self.toast(f"Card {card_num} Scenes Cleared!")
        except Exception as e:
            self.toast(f"Delete Card Err: {str(e)[:30]}")

    def show_data_folder_contents(self):
        try:
            if hasattr(self, 'user_data_dir') and platform == 'android':
                pg_dir = os.path.join(self.user_data_dir, "playground")
            else:
                pg_dir = os.path.abspath("playground")

            os.makedirs(pg_dir, exist_ok=True)
            files = os.listdir(pg_dir)
            file_list_text = "\n".join(files) if files else "Folder is empty!"

            content = BoxLayout(orientation='vertical', spacing=dp(10), padding=dp(10))
            scroll = ScrollView(size_hint=(1, 1))
            lbl = Label(text=file_list_text, size_hint_y=None, font_size='12sp', color=(0, 0.88, 1, 1), halign='left')
            lbl.bind(texture_size=lambda s, w: setattr(s, 'height', w[1]))
            lbl.bind(width=lambda s, w: setattr(s, 'text_size', (w, None)))
            scroll.add_widget(lbl)
            
            btn_close = Button(text="Close", size_hint=(1, None), height=dp(40), bold=True, background_color=(0.12, 0.48, 0.88, 1))
            content.add_widget(scroll)
            content.add_widget(btn_close)

            self.data_popup = Popup(title="Playground Data Files", content=content, size_hint=(0.85, 0.6), auto_dismiss=True)
            btn_close.bind(on_release=lambda x: self.data_popup.dismiss())
            self.data_popup.open()
        except Exception as e:
            self.toast(f"Folder Err: {str(e)[:30]}")

    def confirm_delete_all_data(self):
        try:
            if hasattr(self, 'user_data_dir') and platform == 'android':
                pg_dir = os.path.join(self.user_data_dir, "playground")
            else:
                pg_dir = os.path.abspath("playground")

            if os.path.exists(pg_dir):
                for f in os.listdir(pg_dir):
                    if f.startswith("media_"):
                        try:
                            os.remove(os.path.join(pg_dir, f))
                        except Exception:
                            pass

            json_path = os.path.join(pg_dir, "commands.json")
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump({"comic_pages": [], "character_cards_meta": {}}, f, indent=4, ensure_ascii=False)

            self.character_img_a_path = ""
            self.character_img_b_path = ""
            self.poster_img_path = ""
            self.audio_a_path = ""
            self.audio_b_path = ""
            self.character_name = ""
            
            for i in range(1, 41):
                self.card_names[i] = ""
                self.card_rolls[i] = ""
                self.card_posters[i] = ""
                self.card_imgs[i] = ""
                self.card_imgs_b[i] = ""
                self.card_chapters[i] = "Chapter 1"

            if hasattr(self, 'setting_popup'):
                self.setting_popup.dismiss()

            self.toast("All Roleplays Reset!")
        except Exception as e:
            self.toast(f"Delete Error: {str(e)[:30]}")

    def open_media_selector(self, key_type, is_video=False):
        self.current_target_key = key_type

        if platform == 'android':
            try:
                from android import activity
                from jnius import autoclass

                Intent = autoclass('android.content.Intent')
                PythonActivity = autoclass('org.kivy.android.PythonActivity')

                intent = Intent(Intent.ACTION_GET_CONTENT)
                if 'audio' in key_type:
                    intent.setType("audio/*")
                else:
                    intent.setType("image/*")

                intent.addCategory(Intent.CATEGORY_OPENABLE)

                try:
                    activity.unbind(on_activity_result=self._on_activity_result)
                except Exception:
                    pass

                activity.bind(on_activity_result=self._on_activity_result)
                PythonActivity.mActivity.startActivityForResult(intent, 5005)
                return
            except Exception as e:
                self.toast(f"Intent Error: {str(e)[:30]}")
                return
        else:
            self.toast("Picker works on Android device!")

    def _on_activity_result(self, request_code, result_code, intent_data):
        if request_code == 5005:
            if result_code == -1 and intent_data is not None:
                try:
                    uri = intent_data.getData()
                    if uri is None:
                        clip = intent_data.getClipData()
                        if clip is not None and clip.getItemCount() > 0:
                            uri = clip.getItemAt(0).getUri()

                    if uri is not None:
                        path = self._copy_uri_to_playground(uri)
                        if path and os.path.exists(path):
                            Clock.schedule_once(lambda dt: self._apply_media_path(path), 0)
                        else:
                            self.toast("File load error!")
                    else:
                        self.toast("URI is empty!")
                except Exception as e:
                    self.toast(f"Result Error: {str(e)[:30]}")
            else:
                self.toast("Cancelled")

    def _copy_uri_to_playground(self, uri):
        try:
            from jnius import autoclass
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            cr = PythonActivity.mActivity.getContentResolver()
            in_stream = cr.openInputStream(uri)
            if in_stream is None:
                return None

            is_audio_type = ('audio' in self.current_target_key)
            ext = ".mp3" if is_audio_type else ".jpg"
            
            if hasattr(self, 'user_data_dir') and platform == 'android':
                out_dir = os.path.join(self.user_data_dir, "playground")
            else:
                out_dir = os.path.abspath("playground")
                
            os.makedirs(out_dir, exist_ok=True)
            filename = f"media_{int(time.time())}_{random.randint(1000, 9999)}{ext}"
            out_path = os.path.join(out_dir, filename)

            FileOutputStream = autoclass('java.io.FileOutputStream')
            out_stream = FileOutputStream(out_path)

            copied = False
            try:
                FileUtils = autoclass('android.os.FileUtils')
                FileUtils.copy(in_stream, out_stream)
                copied = True
            except Exception:
                pass

            if not copied:
                BufferedInputStream = autoclass('java.io.BufferedInputStream')
                bis = BufferedInputStream(in_stream)
                buf = bytearray(32768)
                while True:
                    length = bis.read(buf)
                    if length <= 0:
                        break
                    out_stream.write(buf, 0, length)
                bis.close()

            out_stream.flush()
            out_stream.close()
            in_stream.close()

            if os.path.exists(out_path) and os.path.getsize(out_path) > 0:
                return out_path
        except Exception as e:
            self.toast(f"Copy Error: {str(e)[:30]}")
        return None

    def _apply_media_path(self, path):
        if not path or not os.path.exists(path):
            return

        k = self.current_target_key
        if k == 'character_image_a':
            self.character_img_a_path = path
            self.toast("Character A Image Added!")
        elif k == 'character_image_b':
            self.character_img_b_path = path
            self.toast("Character B Image Added!")
        elif k == 'poster_image':
            self.poster_img_path = path
            self.toast("Poster / Front Cover Added!")
        elif k == 'audio_a':
            self.audio_a_path = path
            self.toast("Dialogue Audio A Added!")
        elif k == 'audio_b':
            self.audio_b_path = path
            self.toast("Dialogue Audio B Added!")

    def load_commands_from_json(self):
        try:
            if hasattr(self, 'user_data_dir') and platform == 'android':
                pg_dir = os.path.join(self.user_data_dir, "playground")
            else:
                pg_dir = os.path.abspath("playground")
                
            json_path = os.path.join(pg_dir, "commands.json")
            if os.path.exists(json_path):
                with open(json_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    
                    meta_dict = data.get("character_cards_meta", {})
                    for k, meta in meta_dict.items():
                        idx = int(k)
                        if 1 <= idx <= 40:
                            av_a = meta.get("avatar_a", "")
                            av_b = meta.get("avatar_b", "")
                            poster_name = meta.get("poster_image", "")

                            av_path = os.path.join(pg_dir, av_a) if av_a and os.path.exists(os.path.join(pg_dir, av_a)) else ""
                            av_b_path = os.path.join(pg_dir, av_b) if av_b and os.path.exists(os.path.join(pg_dir, av_b)) else ""
                            poster_path = os.path.join(pg_dir, poster_name) if poster_name and os.path.exists(os.path.join(pg_dir, poster_name)) else ""

                            self.card_names[idx] = meta.get("name", "")
                            self.card_rolls[idx] = meta.get("role", "")
                            self.card_posters[idx] = poster_path
                            self.card_imgs[idx] = av_path
                            self.card_imgs_b[idx] = av_b_path
                            self.card_chapters[idx] = meta.get("current_chapter", "Chapter 1")
        except Exception as e:
            self.toast(f"LoadCmd Error: {str(e)[:30]}")

    def save_edit_screen(self):
        try:
            av_a = self.character_img_a_path.strip()
            av_b = self.character_img_b_path.strip()
            post_img = self.poster_img_path.strip()
            aud_a = self.audio_a_path.strip()
            aud_b = self.audio_b_path.strip()

            if not av_a and not av_b and not post_img:
                self.toast("Error: Add images to save scene!")
                return

            if hasattr(self, 'user_data_dir') and platform == 'android':
                pg_dir = os.path.join(self.user_data_dir, "playground")
            else:
                pg_dir = os.path.abspath("playground")
                
            os.makedirs(pg_dir, exist_ok=True)
            json_path = os.path.join(pg_dir, "commands.json")
            data = {}
            if os.path.exists(json_path):
                try:
                    with open(json_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                except Exception:
                    data = {}

            if "comic_pages" not in data or not isinstance(data["comic_pages"], list):
                data["comic_pages"] = []

            card_key = int(self.active_edit_card_index)
            active_ch = self.card_chapters.get(card_key, self.current_selected_chapter)

            if av_a or av_b or aud_a or aud_b:
                new_scene = {
                    "id": int(time.time() * 1000),
                    "chapter": active_ch,
                    "card_index": card_key,
                    "name": self.character_name if self.character_name else "Roleplay",
                    "avatar_a": os.path.basename(av_a) if av_a else "",
                    "avatar_b": os.path.basename(av_b) if av_b else "",
                    "audio_a": os.path.basename(aud_a) if aud_a else "",
                    "audio_b": os.path.basename(aud_b) if aud_b else "",
                    "timestamp": int(time.time() * 1000)
                }
                data["comic_pages"].append(new_scene)

            if "character_cards_meta" not in data:
                data["character_cards_meta"] = {}

            existing_poster = data["character_cards_meta"].get(str(card_key), {}).get("poster_image", "")
            final_poster = os.path.basename(post_img) if post_img else existing_poster

            data["character_cards_meta"][str(card_key)] = {
                "name": self.character_name,
                "role": "Roleplay",
                "current_chapter": active_ch,
                "poster_image": final_poster,
                "avatar_a": os.path.basename(av_a) if av_a else "",
                "avatar_b": os.path.basename(av_b) if av_b else ""
            }

            self.card_names[card_key] = self.character_name
            if final_poster:
                self.card_posters[card_key] = os.path.join(pg_dir, final_poster)
            self.card_imgs[card_key] = self.character_img_a_path
            self.card_imgs_b[card_key] = self.character_img_b_path
            self.card_chapters[card_key] = active_ch

            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)

            self.toast("Saved: Poster & Scene added!")
            self.switch_to_character_screen()
        except Exception as e:
            self.toast(f"Save Error: {str(e)[:30]}")

    def switch_to_character_screen(self):
        try:
            self.root.current = 'character_screen'
        except Exception as e:
            self.toast(f"Switch Err: {str(e)[:30]}")

    def switch_to_home_screen(self):
        try:
            self.root.current = 'home_screen'
        except Exception as e:
            self.toast(f"Home Switch Err: {str(e)[:30]}")

    def switch_to_chat_screen(self, card_index=None):
        try:
            c_idx = card_index if card_index is not None else self.active_edit_card_index
            c_chap = self.card_chapters.get(c_idx, "Chapter 1")
            
            ch_query = urllib.parse.quote(c_chap)
            web_url = f"http://127.0.0.1:8000/index.html?card={c_idx}&chapter={ch_query}"
            
            if platform == 'android':
                from jnius import autoclass
                Intent = autoclass('android.content.Intent')
                Uri = autoclass('android.net.Uri')
                PythonActivity = autoclass('org.kivy.android.PythonActivity')
                
                intent = Intent(Intent.ACTION_VIEW, Uri.parse(web_url))
                try:
                    intent.setPackage("com.android.chrome")
                    PythonActivity.mActivity.startActivity(intent)
                except Exception:
                    intent.setPackage(None)
                    PythonActivity.mActivity.startActivity(intent)
                self.toast("Opening Big Screen Roleplay...")
            else:
                webbrowser.open(web_url)
        except Exception as e:
            self.toast(f"Play Err: {str(e)[:40]}")

    def switch_to_edit_screen_for(self, card_index):
        try:
            self.active_edit_card_index = card_index
            self.current_active_card_str = str(card_index)
            self.current_selected_chapter = self.card_chapters.get(card_index, "Chapter 1")
            
            self.character_name = self.card_names.get(card_index, "")
            self.poster_img_path = self.card_posters.get(card_index, "")
            self.character_img_a_path = self.card_imgs.get(card_index, "")
            self.character_img_b_path = self.card_imgs_b.get(card_index, "")
            self.audio_a_path = ""
            self.audio_b_path = ""

            self.root.current = 'edit_screen'
        except Exception as e:
            self.toast(f"Edit Switch Err: {str(e)[:30]}")

if __name__ == '__main__':
    BlankKoraApp().run()
