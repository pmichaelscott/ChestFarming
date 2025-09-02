import pynput
from pynput import keyboard, mouse
import time
import json

# List to store all input events
input_events = []

# Dictionary to keep track of key states
key_states = {}

# Dictionary to keep track of mouse movement
last_mouse_position = None
mouse_move_threshold = 20  # Pixels to consider for significant movement

# File to save input data
output_file = 'input_data.json'

# Flag to indicate if the 'b' key was pressed
exit_flag = False

# Counter for steps
step_counter = 0

# Countdown before starting recording
def countdown(seconds):
    for i in range(seconds, 0, -1):
        print(f"Recording will start in {i} seconds...")
        time.sleep(1)
    print("Starting recording now!")

countdown(3)  # 3-second countdown

# Function to add a step value to each event
def create_event(event_type, event_data):
    global step_counter
    event = {**event_data, 'step': step_counter}
    step_counter += 1
    return {'type': event_type, **event}

# Keyboard event handlers
def on_press(key):
    global exit_flag
    try:
        key_char = key.char
    except AttributeError:
        key_char = str(key)
    
    if key_char == 'b':
        exit_flag = True
        return False  # Stop the keyboard listener

    if key_char not in key_states or not key_states[key_char]:
        key_states[key_char] = True
        event_data = {
            'event': 'press',
            'key': key_char,
            'timestamp': time.time()
        }
        input_events.append(create_event('keyboard', event_data))

def on_release(key):
    try:
        key_char = key.char
    except AttributeError:
        key_char = str(key)
    
    if key_char in key_states and key_states[key_char]:
        key_states[key_char] = False
        press_time = time.time()
        duration = (press_time - key_states.get(key_char, press_time)) * 1e6  # Convert to microseconds
        event_data = {
            'event': 'release',
            'key': key_char,
            'timestamp': time.time(),
            'duration_microseconds': duration
        }
        input_events.append(create_event('keyboard', event_data))

# Mouse event handlers
def on_click(x, y, button, pressed):
    event_data = {
        'event': 'press' if pressed else 'release',
        'button': str(button),
        'position': (x, y),
        'timestamp': time.time()
    }
    input_events.append(create_event('mouse', event_data))

def on_scroll(x, y, dx, dy):
    event_data = {
        'event': 'scroll',
        'position': (x, y),
        'scroll': (dx, dy),
        'timestamp': time.time()
    }
    input_events.append(create_event('mouse', event_data))

def on_move(x, y):
    global last_mouse_position
    if last_mouse_position is None:
        last_mouse_position = (x, y)
        return

    move_x, move_y = x - last_mouse_position[0], y - last_mouse_position[1]
    if abs(move_x) >= mouse_move_threshold or abs(move_y) >= mouse_move_threshold:
        event_data = {
            'event': 'move',
            'position': (x, y),
            'timestamp': time.time()
        }
        input_events.append(create_event('mouse', event_data))
        last_mouse_position = (x, y)

# Start keyboard and mouse listeners
keyboard_listener = keyboard.Listener(on_press=on_press, on_release=on_release)
mouse_listener = mouse.Listener(on_click=on_click, on_scroll=on_scroll, on_move=on_move)

keyboard_listener.start()
mouse_listener.start()

# Keep the main thread alive until 'b' is pressed
while not exit_flag:
    time.sleep(0.1)

# Stop mouse listener
mouse_listener.stop()

# Save input data to file
with open(output_file, 'w') as f:
    json.dump(input_events, f, indent=4)

print(f"Input data saved to {output_file}")
