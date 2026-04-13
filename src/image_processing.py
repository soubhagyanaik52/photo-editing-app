import tkinter as tk
from tkinter import ttk, filedialog, simpledialog
from PIL import Image, ImageTk, ImageEnhance, ImageFilter, ImageOps
import cv2
import numpy as np
import speech_recognition as sr

class PhotoEditingApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Photo Editing Application")
        self.master.geometry("1000x700")
        self.master.configure(bg="#2e2e2e")

        self.image = None
        self.image_path = None
        self.cap = None
        self.previewing = False
        self.recording = False
        self.out = None
        self.video_path = None

        self.create_widgets()

    def create_widgets(self):
        # Create title label
        self.title_label = ttk.Label(self.master, text="Photo Editing Application", font=("Helvetica", 20, "bold"), background="#2e2e2e", foreground="white")
        self.title_label.pack(pady=20)

        # Create frames
        self.top_frame = ttk.Frame(self.master, padding=10)
        self.top_frame.pack(side=tk.TOP, fill=tk.X)

        self.left_frame = ttk.Frame(self.master, width=500, height=600, padding=10)
        self.left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.right_frame = ttk.Frame(self.master, width=500, height=600, padding=10)
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Image display
        self.image_label = ttk.Label(self.left_frame)
        self.image_label.pack(expand=True)

        # Brightness and Contrast sliders
        self.brightness_scale = ttk.Scale(self.right_frame, from_=-100, to=100, orient=tk.HORIZONTAL, command=self.adjust_brightness)
        self.brightness_scale.set(0)
        self.brightness_scale.pack(pady=10)
        ttk.Label(self.right_frame, text="Brightness").pack()

        self.contrast_scale = ttk.Scale(self.right_frame, from_=-100, to=100, orient=tk.HORIZONTAL, command=self.adjust_contrast)
        self.contrast_scale.set(0)
        self.contrast_scale.pack(pady=10)
        ttk.Label(self.right_frame, text="Contrast").pack()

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

        self.filter_frame.pack_forget()  # Initially hide the filter frame

        # Emoji support
        self.emoji_button = ttk.Button(self.top_frame, text="Add Emoji", command=self.add_emoji)
        self.emoji_button.pack(side=tk.LEFT, padx=5)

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

        self.voice_button = ttk.Button(self.top_frame, text="Voice Control", command=self.voice_control)
        self.voice_button.pack(side=tk.LEFT, padx=5)

        # Video editing buttons
        self.speed_button = ttk.Button(self.right_frame, text="Change Speed", command=self.change_speed)
        self.speed_button.pack(pady=10)

        self.filter_video_button = ttk.Button(self.right_frame, text="Apply Filter to Video", command=self.apply_filter_to_video)
        self.filter_video_button.pack(pady=10)

    def toggle_filters(self):
        if self.filter_frame.winfo_ismapped():
            self.filter_frame.pack_forget()
        else:
            self.filter_frame.pack(pady=10, fill="x")

    def load_image(self):
        self.image_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png")])
        if self.image_path:
            self.image = Image.open(self.image_path)
            self.display_image(self.image)

    def save_image(self):
        if self.image:
            save_path = filedialog.asksaveasfilename(defaultextension=".jpg", filetypes=[("JPEG files", "*.jpg"), ("PNG files", "*.png")])
            if save_path:
                self.image.save(save_path)

    def reset_image(self):
        if self.image_path:
            self.image = Image.open(self.image_path)
            self.display_image(self.image)
            self.brightness_scale.set(0)
            self.contrast_scale.set(0)

    def display_image(self, image):
        image.thumbnail((500, 500))
        self.tk_image = ImageTk.PhotoImage(image)
        self.image_label.config(image=self.tk_image)
        self.image_label.image = self.tk_image

    def adjust_brightness(self, value):
        if self.image:
            enhancer = ImageEnhance.Brightness(self.image)
            enhanced_image = enhancer.enhance(1 + float(value) / 100)
            self.display_image(enhanced_image)

    def adjust_contrast(self, value):
        if self.image:
            enhancer = ImageEnhance.Contrast(self.image)
            enhanced_image = enhancer.enhance(1 + float(value) / 100)
            self.display_image(enhanced_image)

    def apply_grayscale(self):
        if self.image:
            grayscale_image = ImageOps.grayscale(self.image)
            self.display_image(grayscale_image)

    def apply_blur(self):
        if self.image:
            blurred_image = self.image.filter(ImageFilter.BLUR)
            self.display_image(blurred_image)

    def apply_sharpen(self):
        if self.image:
            sharpened_image = self.image.filter(ImageFilter.SHARPEN)
            self.display_image(sharpened_image)

    def apply_sepia(self):
        if self.image:
            sepia_image = ImageOps.colorize(ImageOps.grayscale(self.image), '#704214', '#C0C080')
            self.display_image(sepia_image)

    def apply_negative(self):
        if self.image:
            negative_image = ImageOps.invert(self.image.convert("RGB"))
            self.display_image(negative_image)

    def apply_edge_detection(self):
        if self.image:
            edge_image = self.image.convert("L").filter(ImageFilter.FIND_EDGES)
            self.display_image(edge_image)

    def apply_emboss(self):
        if self.image:
            emboss_image = self.image.convert("L").filter(ImageFilter.EMBOSS)
            self.display_image(emboss_image)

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
            cartoon_image = Image.fromarray(cartoon)
            self.display_image(cartoon_image)

    def add_emoji(self):
        if self.image:
            emoji_path = filedialog.askopenfilename(filetypes=[("Image files", "*.png")])
            if emoji_path:
                emoji = Image.open(emoji_path)
                self.image.paste(emoji, (50, 50), emoji)
                self.display_image(self.image)

    def preview_camera(self):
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

    def capture_video(self):
        if not self.recording:
            self.cap = cv2.VideoCapture(0)
            fourcc = cv2.VideoWriter_fourcc(*'MJPG')
            self.out = cv2.VideoWriter('output.avi', fourcc, 20.0, (640, 480))
            self.recording = True
            self.update_video()

    def update_video(self):
        if self.recording:
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                self.image = Image.fromarray(frame)
                self.display_image(self.image)
                frame = cv2.cvtColor(np.array(self.image), cv2.COLOR_RGB2BGR)
                self.out.write(frame)
            self.master.after(10, self.update_video)

    def stop_video(self):
        if self.recording:
            self.recording = False
            self.cap.release()
            self.out.release()
            cv2.destroyAllWindows()
            self.video_path = 'output.avi'
            self.display_video()

    def display_video(self):
        if self.video_path:
            cap = cv2.VideoCapture(self.video_path)
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                cv2.imshow('Video', frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            cap.release()
            cv2.destroyAllWindows()

    def change_speed(self):
        if self.video_path:
            speed = simpledialog.askfloat("Input", "Enter speed factor (e.g., 0.5 for slow motion, 2 for fast motion):")
            if speed:
                cap = cv2.VideoCapture(self.video_path)
                fourcc = cv2.VideoWriter_fourcc(*'MJPG')
                out = cv2.VideoWriter('output_speed.avi', fourcc, 20.0 * speed, (640, 480))
                while cap.isOpened():
                    ret, frame = cap.read()
                    if not ret:
                        break
                    out.write(frame)
                cap.release()
                out.release()
                self.video_path = 'output_speed.avi'
                self.display_video()

    def apply_filter_to_video(self):
        if self.video_path:
            filter_choice = simpledialog.askstring("Input", "Enter filter (grayscale, sepia, negative):")
            if filter_choice:
                cap = cv2.VideoCapture(self.video_path)
                fourcc = cv2.VideoWriter_fourcc(*'MJPG')
                out = cv2.VideoWriter('output_filter.avi', fourcc, 20.0, (640, 480))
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
                self.video_path = 'output_filter.avi'
                self.display_video()

    def voice_control(self):
        recognizer = sr.Recognizer()
        with sr.Microphone() as source:
            print("Listening...")
            audio = recognizer.listen(source)
            try:
                command = recognizer.recognize_google(audio).lower()
                print(f"Command: {command}")
                if "grayscale" in command:
                    self.apply_grayscale()
                elif "blur" in command:
                    self.apply_blur()
                elif "sharpen" in command:
                    self.apply_sharpen()
                elif "sepia" in command:
                    self.apply_sepia()
                elif "negative" in command:
                    self.apply_negative()
                elif "edge" in command:
                    self.apply_edge_detection()
                elif "emboss" in command:
                    self.apply_emboss()
                elif "cartoon" in command:
                    self.apply_cartoon()
                elif "brightness" in command:
                    value = int(command.split()[-1])
                    self.brightness_scale.set(value)
                elif "contrast" in command:
                    value = int(command.split()[-1])
                    self.contrast_scale.set(value)
                elif "start video" in command:
                    self.capture_video()
                elif "stop video" in command:
                    self.stop_video()
            except sr.UnknownValueError:
                print("Sorry, I did not understand that.")
            except sr.RequestError:
                print("Could not request results; check your network connection.")

if __name__ == "__main__":
    root = tk.Tk()
    app = PhotoEditingApp(root)
    root.mainloop()