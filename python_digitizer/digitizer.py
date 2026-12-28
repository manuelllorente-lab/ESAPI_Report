import csv
import tkinter as tk
from tkinter import filedialog, messagebox

from PIL import Image, ImageTk

from coordinates import (
    KNOWN_DISTANCE_CM,
    calculate_cm_per_pixel,
    create_axes,
    image_point_to_axis_coordinates,
)


class DigitizerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("JPG Digitizer")
        self.image = None
        self.image_path = None
        self.photo = None
        self.display_scale = 1.0
        self.mode = None
        self.digitizing = False
        self.scale_points = []
        self.axes_points = []
        self.cm_per_pixel = None
        self.axes = None
        self.points = []
        self.output_path = None
        self.status = tk.StringVar(value="Load a JPG image to begin.")
        self.build_ui()

    def build_ui(self):
        toolbar = tk.Frame(self.root)
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        tk.Button(toolbar, text="Load JPG", command=self.load_image).pack(side=tk.LEFT)
        tk.Button(toolbar, text="Set scale (5 cm)", command=self.start_scale).pack(side=tk.LEFT, padx=5)
        tk.Button(toolbar, text="Set axes", command=self.start_axes).pack(side=tk.LEFT)
        tk.Button(toolbar, text="Digitize points", command=self.toggle_digitize).pack(side=tk.LEFT, padx=5)

        self.canvas = tk.Canvas(self.root, width=800, height=600, bg="white", highlightthickness=0, cursor="crosshair")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.create_text(400, 300, text="Load a JPG image", fill="gray", tags="placeholder")

        tk.Label(
            self.root,
            textvariable=self.status,
            anchor="w",
            justify=tk.LEFT,
            wraplength=1000,
        ).pack(fill=tk.X, padx=5, pady=5)

    def load_image(self):
        path = filedialog.askopenfilename(
            title="Load JPG image",
            filetypes=[("JPEG images", "*.jpg *.jpeg"), ("All files", "*.*")],
        )
        if not path:
            return

        try:
            image = Image.open(path).convert("RGB")
        except Exception as exc:
            messagebox.showerror("Cannot load image", str(exc))
            return

        self.image = image
        self.image_path = path
        self.display_scale = min(1000 / image.width, 700 / image.height, 1.0)
        display_width = max(1, round(image.width * self.display_scale))
        display_height = max(1, round(image.height * self.display_scale))
        resized = image.resize((display_width, display_height), Image.Resampling.LANCZOS)
        self.photo = ImageTk.PhotoImage(resized)

        self.canvas.config(width=display_width, height=display_height)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.photo)

        self.mode = None
        self.digitizing = False
        self.scale_points = []
        self.axes_points = []
        self.cm_per_pixel = None
        self.axes = None
        self.points = []
        self.output_path = None
        self.status.set("Image loaded. Set the scale using two points 5 cm apart.")

    def require_image(self):
        if self.image is None:
            messagebox.showinfo("Load image", "Please load a JPG image first.")
            return False
        return True

    def start_scale(self):
        if not self.require_image():
            return
        self.mode = "scale"
        self.digitizing = False
        self.scale_points = []
        self.status.set("Click two points known to be 5 cm apart.")
        self.redraw_overlays()

    def start_axes(self):
        if not self.require_image():
            return
        self.mode = "axes"
        self.digitizing = False
        self.axes_points = []
        self.status.set("Click the center, a point on the X-axis direction, and a point on the Y-axis direction.")
        self.redraw_overlays()

    def toggle_digitize(self):
        if self.digitizing:
            self.digitizing = False
            self.mode = None
            self.status.set(f"Finished. {len(self.points)} points saved to {self.output_path}.")
            return

        if not self.require_image():
            return
        if self.cm_per_pixel is None:
            messagebox.showinfo("Scale required", "Set the scale before digitizing points.")
            return
        if self.axes is None:
            messagebox.showinfo("Axes required", "Set the center and axis directions before digitizing points.")
            return

        path = filedialog.asksaveasfilename(
            title="Save digitized points",
            defaultextension=".txt",
            initialfile="digitized_points.txt",
            filetypes=[("Text files", "*.txt")],
        )
        if not path:
            return

        self.output_path = path
        self.points = []
        try:
            self.write_point_file_header()
        except OSError as exc:
            messagebox.showerror("Cannot create file", str(exc))
            return

        self.digitizing = True
        self.mode = "digitize"
        self.status.set(f"Click points to digitize. Each point is saved to {self.output_path}.")
        self.redraw_overlays()

    def on_canvas_click(self, event):
        if self.image is None or self.mode is None:
            return

        point = event.x / self.display_scale, event.y / self.display_scale
        if not (0 <= point[0] < self.image.width and 0 <= point[1] < self.image.height):
            return

        if self.mode == "scale":
            self.handle_scale_click(point)
        elif self.mode == "axes":
            self.handle_axes_click(point)
        elif self.mode == "digitize":
            self.handle_digitize_click(point)

        self.redraw_overlays()

    def handle_scale_click(self, point):
        self.scale_points.append(point)
        if len(self.scale_points) < 2:
            self.status.set("Click the second point 5 cm from the first point.")
            return

        try:
            self.cm_per_pixel = calculate_cm_per_pixel(self.scale_points[0], self.scale_points[1])
        except ValueError as exc:
            self.scale_points = []
            messagebox.showerror("Invalid scale", str(exc))
            self.status.set("Click two different points 5 cm apart.")
            return

        self.mode = None
        pixels_for_5_cm = KNOWN_DISTANCE_CM / self.cm_per_pixel
        self.status.set(
            f"Scale set: 5 cm = {pixels_for_5_cm:.2f} pixels; {self.cm_per_pixel:.6f} cm/pixel."
        )

    def handle_axes_click(self, point):
        self.axes_points.append(point)
        if len(self.axes_points) < 3:
            remaining = 3 - len(self.axes_points)
            self.status.set(f"Click {remaining} more point(s) to define the center and axis directions.")
            return

        try:
            self.axes = create_axes(self.axes_points[0], self.axes_points[1], self.axes_points[2])
        except ValueError as exc:
            self.axes_points = []
            messagebox.showerror("Invalid axes", str(exc))
            self.status.set("Click the center and two non-collinear axis direction points.")
            return

        self.mode = None
        self.status.set("Axes set. Click Digitize points to start saving coordinates.")

    def handle_digitize_click(self, point):
        try:
            x_cm, y_cm = image_point_to_axis_coordinates(point, self.axes, self.cm_per_pixel)
        except ValueError as exc:
            messagebox.showerror("Cannot convert point", str(exc))
            return

        point_id = len(self.points) + 1
        try:
            self.append_point_to_file(point_id, point, x_cm, y_cm)
        except OSError as exc:
            self.digitizing = False
            self.mode = None
            messagebox.showerror("Cannot save point", str(exc))
            return

        self.points.append({"pixel_x": point[0], "pixel_y": point[1], "x_cm": x_cm, "y_cm": y_cm})
        self.status.set(f"Saved {len(self.points)} points to {self.output_path}. Click Digitize points again to finish.")

    def write_point_file_header(self):
        origin, x_direction, y_direction = self.axes
        pixels_for_5_cm = KNOWN_DISTANCE_CM / self.cm_per_pixel
        with open(self.output_path, "w", encoding="utf-8", newline="") as file:
            file.write(f"# image: {self.image_path}\n")
            file.write(f"# scale: {KNOWN_DISTANCE_CM} cm = {pixels_for_5_cm:.6f} pixels\n")
            file.write(f"# cm_per_pixel: {self.cm_per_pixel:.10f}\n")
            file.write(f"# origin_px: {origin[0]:.3f},{origin[1]:.3f}\n")
            file.write(f"# x_direction: {x_direction[0]:.8f},{x_direction[1]:.8f}\n")
            file.write(f"# y_direction: {y_direction[0]:.8f},{y_direction[1]:.8f}\n")
            file.write("# coordinates are in cm relative to the defined axes\n")
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(["point_id", "x_cm", "y_cm", "pixel_x", "pixel_y"])

    def append_point_to_file(self, point_id, point, x_cm, y_cm):
        with open(self.output_path, "a", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(
                [
                    point_id,
                    f"{x_cm:.6f}",
                    f"{y_cm:.6f}",
                    f"{point[0]:.3f}",
                    f"{point[1]:.3f}",
                ]
            )

    def redraw_overlays(self):
        if self.image is None:
            return
        self.canvas.delete("overlay")

        if self.scale_points:
            for point in self.scale_points:
                self.draw_marker(point, "blue")
            if len(self.scale_points) == 2:
                start = self.to_display(self.scale_points[0])
                end = self.to_display(self.scale_points[1])
                self.canvas.create_line(*start, *end, fill="blue", width=2, tags="overlay")
                middle = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
                self.canvas.create_text(middle[0], middle[1] - 10, text="5 cm", fill="blue", tags="overlay")

        if self.axes is not None:
            origin, x_direction, y_direction = self.axes
            axis_length = max(self.image.width, self.image.height) * 0.25
            origin_display = self.to_display(origin)
            for direction, color, label in ((x_direction, "blue", "X"), (y_direction, "green", "Y")):
                end = origin[0] + direction[0] * axis_length, origin[1] + direction[1] * axis_length
                end_display = self.to_display(end)
                self.canvas.create_line(*origin_display, *end_display, fill=color, width=2, tags="overlay")
                self.canvas.create_text(end_display[0], end_display[1], text=label, fill=color, tags="overlay")
            self.draw_marker(origin, "black")

        for index, point in enumerate(self.points, start=1):
            pixel_point = point["pixel_x"], point["pixel_y"]
            x, y = self.to_display(pixel_point)
            self.canvas.create_oval(x - 4, y - 4, x + 4, y + 4, outline="red", width=2, tags="overlay")
            self.canvas.create_text(x + 8, y - 8, text=str(index), fill="red", anchor="sw", tags="overlay")

    def to_display(self, point):
        return point[0] * self.display_scale, point[1] * self.display_scale

    def draw_marker(self, point, color):
        x, y = self.to_display(point)
        self.canvas.create_oval(x - 4, y - 4, x + 4, y + 4, outline=color, fill=color, tags="overlay")


def main():
    root = tk.Tk()
    DigitizerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
