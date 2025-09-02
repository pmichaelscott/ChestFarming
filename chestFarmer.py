import json
import time
import pydirectinput as pdi
from pynput import keyboard

def loadFile(fileName):
    global input_file 
    global input_events
    input_file = fileName

    with open(input_file, 'r') as f:
        input_events = json.load(f)

exit_flag = False

# Countdown before starting playback
def countdown(seconds):
    for i in range(seconds, 0, -1):
        print(f"Replaying in {i} seconds...")
        time.sleep(1)
    print("Starting replay now!")

countdown(3)  # 3-second countdown

# Function to replay input events
def replay_events(events):
    global exit_flag
    start_time = events[0]['timestamp']  # The start time of the first event
    for event in events:
        if exit_flag:
            print("Playback stopped because 'b' key was pressed.")
            return False
        
        # Print the current event
        # print(f"Replaying event: {event}")
        
        # Calculate the delay since the start time
        time_diff = event['timestamp'] - start_time
        time.sleep(time_diff)  # Sleep until the event's timestamp
        start_time = event['timestamp']  # Update the start time

        if event['type'] == 'keyboard':
            key = event['key']
            if event['event'] == 'press':
                if key == 'b':
                    print("Stopped replaying input events because 'b' key was pressed.")
                    return False  # Stop replay if 'b' key is pressed
                pdi.keyDown(key)
            elif event['event'] == 'release':
                pdi.keyUp(key)
        elif event['type'] == 'mouse':  
            x, y = event['position']
            if event['event'] == 'move':
                pdi.moveTo(x, y, duration=1)
            elif event['event'] == 'press':
                button = event['button'].split('.')[1]  # Extract button name
                pdi.mouseDown(button=button)
            elif event['event'] == 'release':
                button = event['button'].split('.')[1]  # Extract button name
                pdi.mouseUp(button=button)
            elif event['event'] == 'scroll':
                dx, dy = event['scroll']
                pdi.scroll(dy)
    return True

# Keyboard event handler to set the exit flag
def on_press(key):
    global exit_flag
    try:
        key_char = key.char
    except AttributeError:
        key_char = str(key)
    
    if key_char == 'b':
        exit_flag = True
        return False  # Stop the keyboard listener

# Replay the recorded events
# Start the keyboard listener
keyboard_listener = keyboard.Listener(on_press=on_press)
keyboard_listener.start()

counter = 0

# Replay the recorded events
try:
    while not exit_flag:
        loadFile('firstTurn.json')
        continue_replay = replay_events(input_events)
        if continue_replay:
            print("Replayed first turn.")

        print("sleeping!")
        time.sleep(23)

        loadFile('getChest.json')
        continue_replay = replay_events(input_events)
        if continue_replay:
            print("Replayed Get Chest.")

        
        if counter < 38:
            counter += 1
            print("counter is now %s" % counter)
            loadFile('travel.json')
            continue_replay = replay_events(input_events)
            if continue_replay:
                print("Replayed travel.")
            time.sleep(9)
        else:
            counter = 0
            print("Reseting counter to 0")
            loadFile('returnToOrbit.json')
            continue_replay = replay_events(input_events)
            if continue_replay:
                print("Replayed return to orbit.")

            loadFile('returnFromOrbit.json')
            continue_replay = replay_events(input_events)
            if continue_replay:
                print("Replayed found the landing.")

            time.sleep(1)

            loadFile('launchLanding.json')
            continue_replay = replay_events(input_events)
            if continue_replay:
                print("Launched the Landing.")
            time.sleep(20)


        
finally:
    keyboard_listener.stop()
