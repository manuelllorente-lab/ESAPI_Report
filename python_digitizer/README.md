# JPG Digitizer

A Tkinter desktop application for displaying a JPG image, defining a physical scale and coordinate axes, and digitizing points into a text file.

## Requirements

- Python 3.8 or newer with Tkinter.
- Pillow for JPEG loading and display.

## Install and run

```bash
cd python_digitizer
python -m pip install -r requirements.txt
python digitizer.py
```

## Workflow

1. Click **Load JPG** and select an image.
2. Click **Set scale (5 cm)**, then click two image points known to be 5 cm apart.
3. Click **Set axes**, then click:
   - The coordinate-system center.
   - A point defining the X-axis direction.
   - A point defining the Y-axis direction.

   The directions must not be collinear. Coordinates are calculated in the defined axis basis, so the axes do not have to be perpendicular.
4. Click **Digitize points** and choose a text-file destination. Each image click appends a point to the file. Click **Digitize points** again to finish.

The application assumes square image pixels. Display scaling is uniform, and exported pixel coordinates refer to the original image.

## Text-file format

The file starts with metadata comments describing the image, scale, origin, and axis directions. Point rows use these columns:

```text
point_id,x_cm,y_cm,pixel_x,pixel_y
```

`x_cm` and `y_cm` are coordinates in centimetres relative to the defined axes.

## Tests

```bash
cd python_digitizer
python -m unittest -v test_coordinates.py
```
