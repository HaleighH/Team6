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

# GPIO pins
FORWARD_PIN = 26
REVERSE_PIN = 19

DEBOUNCE_SECONDS = 0.3
DIRECTION_DELAY = 0.05


class BedApp(App):

    def build(self):

        # Set up GPIO pins
        self.request = gpiod.request_lines(
            "/dev/gpiochip0",
            consumer="motor-control",
            config={
                FORWARD_PIN: gpiod.LineSettings(
                    direction=Direction.OUTPUT
                ),
                REVERSE_PIN: gpiod.LineSettings(
                    direction=Direction.OUTPUT
                ),
            },
        )

        # Start with both directions OFF
        self.request.set_value(FORWARD_PIN, Value.INACTIVE)
        self.request.set_value(REVERSE_PIN, Value.INACTIVE)

        # Motor variables
        self.motor_on = False
        self.direction = "Forward"
        self.last_toggle = 0.0

        # Load screens
        Builder.load_file('screens.kv')

        sm = ScreenManager()
        sm.add_widget(FirstScreen(name='first'))
        sm.add_widget(SecondScreen(name='second'))

        return sm

    # Turn motor ON or OFF
    def toggle_motor(self, button):

        now = time.monotonic()

        if now - self.last_toggle < DEBOUNCE_SECONDS:
            return

        self.last_toggle = now

        if self.motor_on:
            # Turn both directions OFF
            self.request.set_value(FORWARD_PIN, Value.INACTIVE)
            self.request.set_value(REVERSE_PIN, Value.INACTIVE)

            self.motor_on = False
            button.text = "START MOTOR"

        else:
            # Activate selected direction
            if self.direction == "Forward":
                self.request.set_value(REVERSE_PIN, Value.INACTIVE)
                self.request.set_value(FORWARD_PIN, Value.ACTIVE)

            else:
                self.request.set_value(FORWARD_PIN, Value.INACTIVE)
                self.request.set_value(REVERSE_PIN, Value.ACTIVE)

            self.motor_on = False
            button.text = "STOP MOTOR"

    # Change motor direction
    def change_direction(self, button):

        now = time.monotonic()

        if now - self.last_toggle < DEBOUNCE_SECONDS:
            return

        self.last_toggle = now

        # Turn both directions OFF before changing
        self.request.set_value(FORWARD_PIN, Value.INACTIVE)
        self.request.set_value(REVERSE_PIN, Value.INACTIVE)

        # Update direction
        if self.direction == "Forward":
            self.direction = "Reverse"
        else:
            self.direction = "Forward"

        # If motor was running, activate the new direction
        if self.motor_on:

            time.sleep(DIRECTION_DELAY)

            if self.direction == "Forward":
                self.request.set_value(FORWARD_PIN, Value.ACTIVE)
            else:
                self.request.set_value(REVERSE_PIN, Value.ACTIVE)

        # Update direction button
        button.text = "Direction: " + self.direction

        # If motor is stopped, leave both outputs OFF

    # Turn motor OFF when application closes
    def on_stop(self):

        if hasattr(self, 'request'):
            self.request.set_value(FORWARD_PIN, Value.INACTIVE)
            self.request.set_value(REVERSE_PIN, Value.INACTIVE)
            self.request.release()


BedApp().run()
