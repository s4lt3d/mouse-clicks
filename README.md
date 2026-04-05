# Mouse Clicks Finder

A GUI tool that records screen regions around mouse clicks for later visual search and automation. Perfect for automating repetitive UI interactions.

## Features

- **Click-based capture:** Click anywhere on screen to capture that region
- **Uniqueness verification:** Uses OpenCV template matching to ensure captured regions are unique
- **Persistent storage:** Saves regions to `captured_regions.pkl` across sessions
- **Visual grid:** Displays all captured regions in a Tkinter GUI
- **Thread-safe:** Captures work smoothly without blocking the UI

## Requirements

- Python 3.6+
- `opencv-python` — template matching
- `numpy` — image arrays
- `pyscreenshot` — screenshot capture
- `pynput` — mouse listening
- `Pillow` — image handling

## Installation

```bash
pip install opencv-python numpy pyscreenshot pynput Pillow
```

## Usage

1. **Run the script:**
   ```bash
   python mouse_clicks_finder.py
   ```

2. **Click anywhere on screen** (outside the app window) to capture that region

3. **Verify uniqueness:** The tool automatically checks if the captured region is unique using OpenCV template matching

4. **View regions:** Captured regions appear in the Tkinter GUI grid

## Output

- **State file:** `captured_regions.pkl` — pickled list of captured regions, loaded on startup
- **GUI display:** Visual grid of all captured regions

## Configuration

Edit these constants at the top of the file:

- Minimum/maximum crop window sizes
- Template matching confidence threshold
- GUI grid layout dimensions

## Notes

- Click outside the application window to capture (clicking inside the app may not register)
- Captured regions are stored as image arrays in the `.pkl` file
- For searching these regions later, use OpenCV's `cv2.matchTemplate()` on screen captures
- Large captures (many regions) may slow down startup as the pickle file grows
