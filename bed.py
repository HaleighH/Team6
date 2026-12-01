import time # debounce timer (time.monotonic()).

from kivy.config import Config
# Kivy's Config controls: Must be set before other Kivy imports: 
#remove taskbar 
Config.set('graphics', 'fullscreen', 'auto')
# treat the mouse as a plain mouse and not draw the red "multitouch dot" on long presses
Config.set("input", "mouse", "mouse,disable_multitouch")

import gpiod # library that controls the Pi's GPIO pins.
from gpiod.line import Direction, Value # Direction (input or output) and Value (on or off)
from kivy.app import App # base class for every Kivy program
from kivy.uix.button import Button # clickable widget
from kivy.uix.floatlayout import FloatLayout # freely position and size UI elements
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.lang import Builder

# multiple screens
from kivy.uix.screenmanager import ScreenManager, Screen

class FirstScreen(Screen):
    pass

class SecondScreen(Screen):
    pass

MOTOR_PIN = 26
DEBOUNCE_SECONDS = 0.3 # how long to ignore extra taps after one registers


class BedApp(App): # Defines your app by inheriting from Kivy's App
    def build(self): # returns display (called once)
        #Load screens.kv
        Builder.load_file('screens.kv')
        # Screen
        sm= ScreenManager()
        sm.add_widget(FirstScreen(name='first'))
        sm.add_widget(SecondScreen(name='second'))
        return sm
    # CHAT Set up GPIO
        self.request = gpiod.request_lines(
            "/dev/gpiochip0",
            consumer="motor-button",
            config={
                MOTOR_PIN: gpiod.LineSettings(
                    direction=Direction.OUTPUT
                )
            },
        )

        self.request.set_value(MOTOR_PIN, Value.INACTIVE)

        self.motor_on = False
        self.last_toggle = 0.0

        # Load screens
        Builder.load_file('screens.kv')

        sm = ScreenManager()
        sm.add_widget(FirstScreen(name='first'))
        sm.add_widget(SecondScreen(name='second'))

        return sm

    # Motor button function
    def toggle_motor(self, button):

        now = time.monotonic()

        if now - self.last_toggle < DEBOUNCE_SECONDS:
            return

        self.last_toggle = now

        self.motor_on = not self.motor_on

        if self.motor_on:
            self.request.set_value(MOTOR_PIN, Value.ACTIVE)
            button.text = "ON"
        else:
            self.request.set_value(MOTOR_PIN, Value.INACTIVE)
            button.text = "OFF"

    def on_stop(self):

        if hasattr(self, 'request'):
            self.request.set_value(MOTOR_PIN, Value.INACTIVE)
            self.request.release()
BedApp().run()
