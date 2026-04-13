import tkinter as tk
from tkinter import ttk, filedialog, simpledialog, Canvas
from PIL import Image, ImageTk, ImageEnhance, ImageFilter, ImageOps, ImageDraw, ImageFont
import cv2
import numpy as np
import os
import math
from datetime import datetime

class PhotoEditingApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Photo and video Editing Application")
        self.master.geometry("1200x800")
        self.master.configure(bg="#E6E6FA")  # Light lavender background

        self.image = None
        self.original_image = None
        self.image_path = None
        self.cap = None
        self.previewing = False
        self.recording = False
        self.out = None
        self.video_path = None

        self.create_widgets()

    def create_widgets(self):
        # Create title label
        self.title_label = ttk.Label(self.master, text="Photo Editing Application", font=("Helvetica", 20, "bold"), background="#E6E6FA", foreground="black")
        self.title_label.pack(pady=20)

        # Create frames
        self.top_frame = ttk.Frame(self.master, padding=10, style="TFrame")
        self.top_frame.pack(side=tk.TOP, fill=tk.X)

        self.left_frame = ttk.Frame(self.master, width=600, height=600, padding=10, style="TFrame")
        self.left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.right_frame = ttk.Frame(self.master, width=600, height=600, padding=10, style="TFrame")
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Image display
        self.image_label = ttk.Label(self.left_frame)
        self.image_label.pack(expand=True)

        # Video display
        self.video_label = ttk.Label(self.left_frame)
        self.video_label.pack(expand=True)

        # Brightness and Contrast sliders
        self.brightness_scale = ttk.Scale(self.right_frame, from_=-100, to=100, orient=tk.HORIZONTAL, command=self.adjust_brightness)
        self.brightness_scale.set(0)
        self.brightness_scale.pack(pady=10)
        ttk.Label(self.right_frame, text="Brightness", background="#E6E6FA", foreground="black").pack()

        self.contrast_scale = ttk.Scale(self.right_frame, from_=-100, to=100, orient=tk.HORIZONTAL, command=self.adjust_contrast)
        self.contrast_scale.set(0)
        self.contrast_scale.pack(pady=10)
        ttk.Label(self.right_frame, text="Contrast", background="#E6E6FA", foreground="black").pack()

        # Collapsible filter panel
        self.filter_button = ttk.Button(self.top_frame, text="Filters", command=self.toggle_filters)
        self.filter_button.pack(side=tk.LEFT, padx=5)

        self.filter_frame = ttk.Frame(self.right_frame)
        self.filter_frame.pack(pady=10, fill="x")

        self.grayscale_button = ttk.Button(self.filter_frame, text="Grayscale", command=self.apply_grayscale)
        self.grayscale_button.pack(pady=5)

        self.blur_button = ttk.Button(self.filter_frame, text="Blur", command=self.apply_blur)
        self.blur_button.pack(pady=5)

        self.sharpen_button = ttk.Button(self.filter_frame, text="Sharpen", command=self.apply_sharpen)
        self.sharpen_button.pack(pady=5)

        self.sepia_button = ttk.Button(self.filter_frame, text="Sepia", command=self.apply_sepia)
        self.sepia_button.pack(pady=5)

        self.negative_button = ttk.Button(self.filter_frame, text="Negative", command=self.apply_negative)
        self.negative_button.pack(pady=5)

        self.edge_button = ttk.Button(self.filter_frame, text="Edge Detection", command=self.apply_edge_detection)
        self.edge_button.pack(pady=5)

        self.emboss_button = ttk.Button(self.filter_frame, text="Emboss", command=self.apply_emboss)
        self.emboss_button.pack(pady=5)

        self.cartoon_button = ttk.Button(self.filter_frame, text="Cartoon", command=self.apply_cartoon)
        self.cartoon_button.pack(pady=5)

        self.rotate_button = ttk.Button(self.filter_frame, text="Rotate Image", command=self.rotate_image)
        self.rotate_button.pack(pady=5)

        self.flip_button = ttk.Button(self.filter_frame, text="Flip Image", command=self.flip_image)
        self.flip_button.pack(pady=5)

        self.add_text_button = ttk.Button(self.filter_frame, text="Add Text", command=self.add_text)
        self.add_text_button.pack(pady=5)

        self.filter_frame.pack_forget()  # Initially hide the filter frame

        # File operation buttons
        self.load_button = ttk.Button(self.top_frame, text="Load Image", command=self.load_image)
        self.load_button.pack(side=tk.LEFT, padx=5)

        self.save_button = ttk.Button(self.top_frame, text="Save Image", command=self.save_image)
        self.save_button.pack(side=tk.LEFT, padx=5)

        self.reset_button = ttk.Button(self.top_frame, text="Reset", command=self.reset_image)
        self.reset_button.pack(side=tk.LEFT, padx=5)

        self.preview_button = ttk.Button(self.top_frame, text="Preview Camera", command=self.preview_camera)
        self.preview_button.pack(side=tk.LEFT, padx=5)

        self.capture_button = ttk.Button(self.top_frame, text="Capture Image", command=self.capture_image)
        self.capture_button.pack(side=tk.LEFT, padx=5)

        # Video control buttons
        self.start_video_button = ttk.Button(self.top_frame, text="Start Video", command=self.start_video)
        self.start_video_button.pack(side=tk.LEFT, padx=5)

        self.stop_video_button = ttk.Button(self.top_frame, text="Stop Video", command=self.stop_video)
        self.stop_video_button.pack(side=tk.LEFT, padx=5)

        # Video properties button
        self.video_properties_button = ttk.Button(self.top_frame, text="Video Properties", command=self.toggle_video_properties)
        self.video_properties_button.pack(side=tk.LEFT, padx=5)

        self.video_properties_frame = ttk.Frame(self.right_frame)
        self.video_properties_frame.pack(pady=10, fill="x")

        self.speed_button = ttk.Button(self.video_properties_frame, text="Change Speed", command=self.change_speed)
        self.speed_button.pack(pady=5)

        self.filter_video_button = ttk.Button(self.video_properties_frame, text="Apply Filter to Video", command=self.apply_filter_to_video)
        self.filter_video_button.pack(pady=5)

        self.video_properties_frame.pack_forget()  # Initially hide the video properties frame

    def toggle_filters(self):
        if self.filter_frame.winfo_ismapped():
            self.filter_frame.pack_forget()
        else:
            self.filter_frame.pack(pady=10, fill="x")

    def toggle_video_properties(self):
        if self.video_properties_frame.winfo_ismapped():
            self.video_properties_frame.pack_forget()
        else:
            self.video_properties_frame.pack(pady=10, fill="x")

    def load_image(self):
        self.image_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png")])
        if self.image_path:
            self.image = Image.open(self.image_path)
            self.original_image = self.image.copy()
            self.display_image(self.image)
            self.video_label.config(image='')  # Remove video preview
            self.video_label.pack_forget()  # Hide video label
            self.image_label.pack(expand=True)  # Show image label

    def save_image(self):
        if self.image:
            save_path = filedialog.asksaveasfilename(defaultextension=".jpg", filetypes=[("JPEG files", "*.jpg"), ("PNG files", "*.png")])
            if save_path:
                if save_path.endswith(".jpg") or save_path.endswith(".jpeg"):
                    image_to_save = self.image.convert("RGB")
                else:
                    image_to_save = self.image
                image_to_save.save(save_path)

    def reset_image(self):
        if self.original_image:
            self.image = self.original_image.copy()
            self.display_image(self.image)
            self.brightness_scale.set(0)
            self.contrast_scale.set(0)

    def display_image(self, image):
        image.thumbnail((600, 600))
        self.tk_image = ImageTk.PhotoImage(image)
        self.image_label.config(image=self.tk_image)
        self.image_label.image = self.tk_image

    def adjust_brightness(self, value):
        if self.image:
            enhancer = ImageEnhance.Brightness(self.image)
            self.image = enhancer.enhance(1 + float(value) / 100)
            self.display_image(self.image)

    def adjust_contrast(self, value):
        if self.image:
            enhancer = ImageEnhance.Contrast(self.image)
            self.image = enhancer.enhance(1 + float(value) / 100)
            self.display_image(self.image)

    def apply_grayscale(self):
        if self.image:
            self.image = ImageOps.grayscale(self.image)
            self.display_image(self.image)

    def apply_blur(self):
        if self.image:
            self.image = self.image.filter(ImageFilter.BLUR)
            self.display_image(self.image)

    def apply_sharpen(self):
        if self.image:
            self.image = self.image.filter(ImageFilter.SHARPEN)
            self.display_image(self.image)

    def apply_sepia(self):
        if self.image:
            self.image = ImageOps.colorize(ImageOps.grayscale(self.image), '#704214', '#C0C080')
            self.display_image(self.image)

    def apply_negative(self):
        if self.image:
            self.image = ImageOps.invert(self.image.convert("RGB"))
            self.display_image(self.image)

    def apply_edge_detection(self):
        if self.image:
            self.image = self.image.convert("L").filter(ImageFilter.FIND_EDGES)
            self.display_image(self.image)

    def apply_emboss(self):
        if self.image:
            self.image = self.image.convert("L").filter(ImageFilter.EMBOSS)
            self.display_image(self.image)

    def apply_cartoon(self):
        if self.image:
            img = np.array(self.image)
            if img.ndim == 2:  # If the image is grayscale, convert it to a 3-channel image
                img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
            elif img.shape[2] == 4:  # If the image has an alpha channel, convert it to 3-channel
                img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            gray = cv2.medianBlur(gray, 5)
            edges = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 9)
            color = cv2.bilateralFilter(img, 9, 300, 300)
            cartoon = cv2.bitwise_and(color, color, mask=edges)
            self.image = Image.fromarray(cartoon)
            self.display_image(self.image)

    def rotate_image(self):
        if self.image:
            self.image = self.image.rotate(90, expand=True)
            self.display_image(self.image)

    def flip_image(self):
        if self.image:
            self.image = ImageOps.mirror(self.image)
            self.display_image(self.image)

    def add_text(self):
        if self.image:
            text = simpledialog.askstring("Input", "Enter text to add:")
            if text:
                draw = ImageDraw.Draw(self.image)
                font = ImageFont.truetype("arial.ttf", 40)
                draw.text((10, 10), text, font=font, fill="white")
                self.display_image(self.image)

    def preview_camera(self):
        self.stop_video()  # Ensure any ongoing video is stopped
        self.video_label.pack_forget()  # Hide video label
        self.image_label.pack(expand=True)  # Show image label
        if not self.previewing:
            self.cap = cv2.VideoCapture(0)
            self.previewing = True
            self.update_preview()

    def update_preview(self):
        if self.previewing:
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                self.image = Image.fromarray(frame)
                self.display_image(self.image)
            self.master.after(10, self.update_preview)

    def capture_image(self):
        if self.previewing:
            self.previewing = False
            self.cap.release()
            self.display_image(self.image)

    def start_video(self):
        self.image_label.pack_forget()  # Hide image label
        self.video_label.pack(expand=True)  # Show video label
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            print("Unable to open the camera")
        else:
            fourcc = cv2.VideoWriter_fourcc(*'XVID')
            self.video_path = os.path.join(os.getcwd(), 'output.avi')
            self.out = cv2.VideoWriter(self.video_path, fourcc, 20.0, (640, 480))
            self.recording = True
            self.update_video()

    def update_video(self):
        if self.recording:
            ret, frame = self.cap.read()
            if not ret:
                print("Unable to detect frame")
                return
            timestamp = datetime.now().strftime('%H:%M:%S')
            position = (490, 25)
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 1
            color = (0, 0, 0)
            thickness = 2
            cv2.putText(frame, timestamp, position, font, font_scale, color, thickness)
            self.out.write(frame)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame)
            imgtk = ImageTk.PhotoImage(image=img)
            self.video_label.imgtk = imgtk
            self.video_label.configure(image=imgtk)
            self.master.after(10, self.update_video)

    def stop_video(self):
        if self.recording:
            self.recording = False
            self.cap.release()
            self.out.release()
            cv2.destroyAllWindows()
            print(f"Video saved to {self.video_path}")
            if os.path.exists(self.video_path):
                print(f"File {self.video_path} exists.")
            else:
                print(f"File {self.video_path} does not exist.")
            self.display_last_frame()

    def display_last_frame(self):
        if self.video_path:
            cap = cv2.VideoCapture(self.video_path)
            if not cap.isOpened():
                print(f"Error: Could not open video file at {self.video_path}")
                return
            cap.set(cv2.CAP_PROP_POS_FRAMES, cap.get(cv2.CAP_PROP_FRAME_COUNT) - 1)
            ret, frame = cap.read()
            if ret:
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame)
                imgtk = ImageTk.PhotoImage(image=img)
                self.video_label.imgtk = imgtk
                self.video_label.configure(image=imgtk)
            cap.release()

    def display_video(self):
        if self.video_path:
            cap = cv2.VideoCapture(self.video_path)
            if not cap.isOpened():
                print(f"Error: Could not open video file at {self.video_path}")
                return
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame)
                imgtk = ImageTk.PhotoImage(image=img)
                self.video_label.imgtk = imgtk
                self.video_label.configure(image=imgtk)
                self.master.update_idletasks()
                self.master.update()
            cap.release()

    def change_speed(self):
        if self.video_path:
            speed = simpledialog.askfloat("Input", "Enter speed factor (e.g., 0.5 for slow motion, 2 for fast motion):")
            if speed:
                cap = cv2.VideoCapture(self.video_path)
                fourcc = cv2.VideoWriter_fourcc(*'XVID')
                output_speed_path = os.path.join(os.getcwd(), 'output_speed.avi')
                out = cv2.VideoWriter(output_speed_path, fourcc, 20.0 * speed, (640, 480))
                while cap.isOpened():
                    ret, frame = cap.read()
                    if not ret:
                        break
                    out.write(frame)
                cap.release()
                out.release()
                self.video_path = output_speed_path
                self.display_video()

    def apply_filter_to_video(self):
        if self.video_path:
            filter_choice = simpledialog.askstring("Input", "Enter filter (grayscale, sepia, negative):")
            if filter_choice:
                cap = cv2.VideoCapture(self.video_path)
                fourcc = cv2.VideoWriter_fourcc(*'XVID')
                output_filter_path = os.path.join(os.getcwd(), 'output_filter.avi')
                out = cv2.VideoWriter(output_filter_path, fourcc, 20.0, (640, 480))
                while cap.isOpened():
                    ret, frame = cap.read()
                    if not ret:
                        break
                    if filter_choice == "grayscale":
                        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                        frame = cv2.cvtColor(frame, cv2.COLOR_GRAY2BGR)
                    elif filter_choice == "sepia":
                        frame = cv2.transform(frame, np.matrix([[0.272, 0.534, 0.131],
                                                                [0.349, 0.686, 0.168],
                                                                [0.393, 0.769, 0.189]]))
                    elif filter_choice == "negative":
                        frame = cv2.bitwise_not(frame)
                    out.write(frame)
                cap.release()
                out.release()
                self.video_path = output_filter_path
                self.display_video()

if __name__ == "__main__":
    root = tk.Tk()
    style = ttk.Style()
    style.configure("TFrame", background="#E6E6FA")  # Light lavender background
    style.configure("TButton", background="#4a4a4a", foreground="black")
    style.configure("TLabel", background="#E6E6FA", foreground="black")
    app = PhotoEditingApp(root)
    root.mainloop()