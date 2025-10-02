import cv2
import numpy as np
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import os

class RGBAdjusterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("RGB Adjuster")
        self.root.geometry("700x700")
        self.root.resizable(True, True)
        
        # Global variables
        self.original = None
        self.current_image = None
        self.sliders = {}
        self.slider_labels = {}
        
        self.setup_ui()
        
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights for responsiveness
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Image display label
        self.img_label = tk.Label(main_frame, bg='lightgray', relief='sunken')
        self.img_label.grid(row=0, column=0, columnspan=3, padx=10, pady=10, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Sliders
        self.create_slider("Red", 1, main_frame)
        self.create_slider("Green", 2, main_frame)
        self.create_slider("Blue", 3, main_frame)
        
        # Info label
        self.info_label = tk.Label(main_frame, text="Load an image to begin", fg="gray")
        self.info_label.grid(row=4, column=0, columnspan=3, pady=5)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=3, pady=15)
        
        ttk.Button(button_frame, text="Load Image", command=self.load_image).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Reset", command=self.reset).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Save Image", command=self.save_image).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Original", command=self.show_original).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Adjusted", command=self.show_adjusted).pack(side=tk.LEFT, padx=5)
        
        # Configure main_frame grid weights for responsiveness
        main_frame.rowconfigure(0, weight=1)
        
    def create_slider(self, name, row, parent):
        var = tk.DoubleVar(value=100)
        
        # Label for name
        label = tk.Label(parent, text=f"{name}:", width=8, anchor="e")
        label.grid(row=row, column=0, padx=10, pady=8, sticky="e")
        
        # Slider
        slider = ttk.Scale(parent, from_=0, to=200, orient="horizontal",
                          variable=var, length=300,
                          command=lambda x: self.update())
        slider.grid(row=row, column=1, padx=10, pady=8, sticky=(tk.W, tk.E))
        
        # Label for percentage value
        value_label = tk.Label(parent, text="100%", width=5, anchor="w")
        value_label.grid(row=row, column=2, padx=10, pady=8, sticky="w")
        
        self.sliders[name] = var
        self.slider_labels[name] = value_label
        
    def load_image(self):
        initial_dir = os.path.expanduser("~/Pictures")
        if not os.path.exists(initial_dir):
            initial_dir = os.getcwd()
            
        file_path = filedialog.askopenfilename(
            initialdir=initial_dir,
            title="Select Photo",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff"),
                ("All files", "*.*")
            ]
        )
        
        if not file_path:
            return
            
        try:
            img = cv2.imread(file_path)
            if img is None:
                raise ValueError("Unsupported image format or corrupted file")
                
            # Resize to fit within 500x500 while preserving aspect ratio
            h, w = img.shape[:2]
            scale = min(500 / w, 500 / h)
            new_w, new_h = int(w * scale), int(h * scale)
            
            img = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)
            self.original = img.copy()
            self.current_image = img.copy()
            
            self.info_label.config(text=f"Loaded: {os.path.basename(file_path)} ({new_w}x{new_h})")
            self.update()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load image: {str(e)}")
            
    def reset(self):
        for name in self.sliders:
            self.sliders[name].set(100)
        self.update()
        
    def show_original(self):
        if self.original is not None:
            self.current_image = self.original.copy()
            self.display_image(self.original)
            
    def show_adjusted(self):
        self.update()
        
    def save_image(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded to save.")
            return
            
        file_path = filedialog.asksaveasfilename(
            defaultextension=".jpg",
            filetypes=[
                ("JPEG", "*.jpg"),
                ("PNG", "*.png"),
                ("BMP", "*.bmp"),
                ("TIFF", "*.tiff")
            ],
            initialfile=f"adjusted_{int(self.sliders['Red'].get())}_{int(self.sliders['Green'].get())}_{int(self.sliders['Blue'].get())}.jpg"
        )
        
        if file_path:
            try:
                # Use current adjusted image
                rgb_image = cv2.cvtColor(self.current_image, cv2.COLOR_BGR2RGB)
                Image.fromarray(rgb_image).save(file_path, quality=95)
                messagebox.showinfo("Success", f"Image saved successfully!\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save image: {str(e)}")
                
    def update(self):
        if self.original is None:
            return
            
        r = self.sliders["Red"].get()
        g = self.sliders["Green"].get()
        b = self.sliders["Blue"].get()

        # Update labels
        for name, value in [("Red", r), ("Green", g), ("Blue", b)]:
            self.slider_labels[name].config(text=f"{value:.0f}%")

        # Adjust image
        adjusted = self.original.astype(np.float32).copy()
        adjusted[:, :, 2] *= r / 100.0  # Red
        adjusted[:, :, 1] *= g / 100.0  # Green
        adjusted[:, :, 0] *= b / 100.0  # Blue
        adjusted = np.clip(adjusted, 0, 255).astype(np.uint8)
        self.current_image = adjusted

        self.display_image(adjusted)
        
    def display_image(self, image):
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        im_pil = Image.fromarray(rgb_image)
        imgtk = ImageTk.PhotoImage(image=im_pil)
        self.img_label.imgtk = imgtk
        self.img_label.config(image=imgtk)

# Run the application
if __name__ == "__main__":
    root = tk.Tk()
    app = RGBAdjusterApp(root)
    root.mainloop()