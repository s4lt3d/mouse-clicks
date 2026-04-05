import cv2
import numpy as np
import pyscreenshot as ImageGrab
from pynput import mouse
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import threading
import time
import pickle
import os

captured_regions = []  # List to store captured regions
lock = threading.Lock()  # Lock to prevent concurrent access
searching = False  # Flag to control the search loop
listener = None  # Mouse listener reference
save_file = "captured_regions.pkl"  # File to save the captured regions

def load_state():
    global captured_regions
    if os.path.exists(save_file):
        with open(save_file, "rb") as f:
            captured_regions = pickle.load(f)

def save_state():
    with open(save_file, "wb") as f:
        pickle.dump(captured_regions, f)

def unique_capture(x, y, initial_size=30, step=10, max_size=200):
    screen = np.array(ImageGrab.grab())  # Grab the whole screen
    gray_screen = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)

    size = initial_size
    unique = False

    while not unique and size <= max_size:
        left = max(int(x - size // 2), 0)
        top = max(int(y - size // 2), 0)
        right = min(int(x + size // 2), screen.shape[1])
        bottom = min(int(y + size // 2), screen.shape[0])

        # Crop the region around the cursor
        img = gray_screen[top:bottom, left:right]
        result = cv2.matchTemplate(gray_screen, img, cv2.TM_CCOEFF_NORMED)
        loc = np.where(result >= 0.99)  # Threshold for matching, near exact matches

        if len(loc[0]) == 1:  # Check if there is exactly one match
            unique = True
        else:
            size += step  # Increase the size for the next attempt

    if unique:
        return img, (left, top, right, bottom)
    else:
        return None, None

def on_click(x, y, button, pressed):
    if pressed and not searching:
        if not click_in_window(x, y):  # Check if the click is outside the window
            with lock:  # Ensure thread safety
                img, bbox = unique_capture(x, y)
                if img is not None:
                    captured_regions.append((img, bbox))
                    update_image_grid()
                    save_state()  # Save state after each capture
                else:
                    messagebox.showinfo("Info", "Failed to find a unique region")

def click_in_window(x, y):
    root_x = root.winfo_rootx()
    root_y = root.winfo_rooty()
    root_width = root.winfo_width()
    root_height = root.winfo_height()

    if root_x <= x <= root_x + root_width and root_y <= y <= root_y + root_height:
        return True
    return False

def update_image_grid():
    for widget in image_frame.winfo_children():
        widget.destroy()

    for i, (img, _) in enumerate(captured_regions):
        img = Image.fromarray(img)
        img = img.resize((100, 100))  # Resize for display
        img_tk = ImageTk.PhotoImage(image=img)

        label_img = tk.Label(image_frame, image=img_tk)
        label_img.image = img_tk
        label_img.grid(row=i // 4, column=i % 4 * 2, padx=5, pady=5)

        # Add a button to remove this specific image
        remove_button = tk.Button(image_frame, text="Remove", command=lambda i=i: remove_image(i))
        remove_button.grid(row=i // 4, column=i % 4 * 2 + 1, padx=5, pady=5)

def remove_image(index):
    with lock:  # Ensure thread safety
        del captured_regions[index]
        update_image_grid()
        save_state()  # Save state after removing an image

def clear_all_images():
    with lock:  # Ensure thread safety
        captured_regions.clear()
        update_image_grid()
        save_state()  # Save state after clearing all images

def click_on_region():
    with lock:  # Ensure thread safety
        for _, bbox in captured_regions:
            left, top, right, bottom = bbox
            # Assuming clicking at the center of the region
            x = (left + right) // 2
            y = (top + bottom) // 2
            # Perform the click action using pynput
            mouse_controller = mouse.Controller()
            mouse_controller.position = (x, y)
            mouse_controller.click(mouse.Button.left, 1)

def start_searching():
    global searching, listener
    searching = True
    if listener:
        listener.stop()  # Stop capturing new images
        listener.join()  # Ensure the listener thread is fully stopped
    search_thread = threading.Thread(target=search_loop)
    search_thread.start()

def stop_searching():
    global searching
    searching = False

def search_loop():
    while searching:
        with lock:
            screen = np.array(ImageGrab.grab())
            gray_screen = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)

            for img, bbox in captured_regions:
                result = cv2.matchTemplate(gray_screen, img, cv2.TM_CCOEFF_NORMED)
                min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
                if max_val >= 0.99:  # Threshold for matching
                    click_x, click_y = max_loc[0] + img.shape[1] // 2, max_loc[1] + img.shape[0] // 2
                    mouse_controller = mouse.Controller()
                    mouse_controller.position = (click_x, click_y)
                    mouse_controller.click(mouse.Button.left, 1)
                    break  # Click on the first found image and exit

        time.sleep(2)  # Wait for 2 seconds before searching again

    # Restart the mouse listener after the search loop ends
    global listener
    listener = mouse.Listener(on_click=on_click)
    listener.start()

# Set up GUI
root = tk.Tk()
root.title("Unique Region Capture")

image_frame = tk.Frame(root)
image_frame.pack()

button_click = tk.Button(root, text="Click on Captured Regions", command=click_on_region)
button_click.pack()

button_clear = tk.Button(root, text="Clear All", command=clear_all_images)
button_clear.pack()

button_start = tk.Button(root, text="Start Search and Click", command=start_searching)
button_start.pack()

button_stop = tk.Button(root, text="Stop Search and Click", command=stop_searching)
button_stop.pack()

# Load previous state
load_state()
update_image_grid()  # Update the grid with the loaded state

# Set up the mouse listener
listener = mouse.Listener(on_click=on_click)
listener.start()

root.mainloop()
listener.stop()

# Save the final state when the program exits
save_state()