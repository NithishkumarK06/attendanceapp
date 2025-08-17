from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.metrics import dp
import random
import re

# This is a mock phone number for OTP simulation
ADMIN_PHONE_NUMBER = '8675013445'

def popup_message(title, message):
    content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
    content.add_widget(Label(text=message, halign='center', valign='middle'))
    close_button = Button(text="OK", size_hint_y=None, height=dp(40))
    content.add_widget(close_button)
    popup = Popup(title=title, content=content, size_hint=(0.8, 0.4))
    close_button.bind(on_release=popup.dismiss)
    popup.open()

def send_otp(phone_number):
    # In a real app, you would integrate with a service like Twilio to send a real OTP.
    # For this example, we'll just generate a random 6-digit number.
    print(f"Simulating sending OTP to {phone_number}...")
    otp = str(random.randint(100000, 999999))
    print(f"Generated OTP: {otp}")
    return otp

def is_valid_password(password):
    if len(password) < 8:
        return False
    if not re.search("[a-zA-Z]", password):
        return False
    if not re.search("[0-9]", password):
        return False
    if not re.search("[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>\/?]", password):
        return False
    return True