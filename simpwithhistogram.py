import cv2
import numpy as np
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class SimpleRGBAdjuster:
    def __init__(self, root):
        self.root = root
        self.root.title("RGB Adjuster")
        self.root.geometry("700x800")
        self.root.configure(bg='#f0f0f0')
        
        self.original_highres = None
        self.display_image = None
        
        self.create_widgets()
    
    def create_widgets(self):
        # Title
        tk.Label(self.root, text="RGB Color Adjuster", font=('Arial', 16, 'bold'), 
                bg='#f0f0f0', fg='#333333').pack(pady=10)
        
        # Main content frame
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill='both', expand=True, padx=20)
        
        # Image display
        self.img_frame = tk.Frame(main_frame, bg='white', relief='sunken', bd=2, height=300)
        self.img_frame.pack(fill='x', pady=5)
        self.img_frame.pack_propagate(False)
        
        self.img_label = tk.Label(self.img_frame, text="No image loaded\nClick 'Load Image' to start", 
                                 bg='white', fg='gray', font=('Arial', 10))
        self.img_label.pack(expand=True)
        
        # Histogram display
        self.hist_frame = tk.Frame(main_frame, bg='white', relief='sunken', bd=2, height=200)
        self.hist_frame.pack(fill='x', pady=5)
        self.hist_frame.pack_propagate(False)
        
        self.hist_label = tk.Label(self.hist_frame, text="Histogram will appear here", 
                                  bg='white', fg='gray', font=('Arial', 10))
        self.hist_label.pack(expand=True)
        self.hist_canvas = None
        
        # Sliders
        control_frame = tk.Frame(main_frame, bg='#f0f0f0')
        control_frame.pack(fill='x', pady=10)
        
        self.sliders = {}
        for color, color_code in [('Red','#ff4444'), ('Green','#44ff44'), ('Blue','#4444ff')]:
            frame = tk.Frame(control_frame, bg='#f0f0f0')
            frame.pack(fill='x', pady=5)
            
            tk.Label(frame, text=color, width=8, anchor='w', font=('Arial', 10, 'bold'), 
                    fg=color_code, bg='#f0f0f0').pack(side='left')
            
            var = tk.DoubleVar(value=100)
            tk.Scale(frame, from_=0, to=200, orient='horizontal', variable=var, 
                    showvalue=True, length=200, command=lambda x: self.update_image()
                   ).pack(side='left', fill='x', expand=True, padx=5)
            self.sliders[color] = var
        
        # Buttons
        btn_frame = tk.Frame(main_frame, bg='#f0f0f0')
        btn_frame.pack(pady=15)
        
        for text, cmd, color in [("Load Image", self.load_image, '#4CAF50'),
                                ("Reset", self.reset, '#FF9800'),
                                ("Save", self.save_image, '#2196F3')]:
            tk.Button(btn_frame, text=text, command=cmd, bg=color, fg='white',
                     font=('Arial', 10, 'bold'), padx=15, pady=8).pack(side='left', padx=8)
    
    def create_histogram(self, image):
        # Clear previous histogram
        if self.hist_canvas:
            self.hist_canvas.get_tk_widget().destroy()
        
        # Convert BGR to RGB for histogram
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Create matplotlib figure
        fig, ax = plt.subplots(figsize=(6, 2), dpi=80)
        fig.patch.set_facecolor('white')
        
        # Calculate histograms for each channel
        colors = ['red', 'green', 'blue']
        for i, color in enumerate(colors):
            hist = cv2.calcHist([rgb_image], [i], None, [256], [0, 256])
            ax.plot(hist, color=color, alpha=0.7, linewidth=1)
        
        ax.set_xlim([0, 255])
        ax.set_facecolor('white')
        ax.grid(True, alpha=0.3)
        ax.set_title('RGB Histogram', fontsize=10)
        ax.set_xlabel('Pixel Value')
        ax.set_ylabel('Frequency')
        
        # Embed in tkinter
        self.hist_canvas = FigureCanvasTkAgg(fig, self.hist_frame)
        self.hist_canvas.draw()
        self.hist_canvas.get_tk_widget().pack(fill='both', expand=True)
        
        # Remove the histogram label
        self.hist_label.pack_forget()
    
    def load_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp")])
        if file_path and (img := cv2.imread(file_path)) is not None:
            self.original_highres = img
            h, w = img.shape[:2]
            scale = min(400 / w, 400 / h)
            self.display_image = cv2.resize(img, (int(w * scale), int(h * scale)))
            self.update_image()
    
    def reset(self):
        for var in self.sliders.values():
            var.set(100)
        self.update_image()
    
    def save_image(self):
        if self.original_highres is not None:
            file_path = filedialog.asksaveasfilename(defaultextension=".png",
                filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")])
            if file_path:
                try:
                    r, g, b = [self.sliders[c].get() / 100.0 for c in ['Red','Green','Blue']]
                    adjusted = self.original_highres.astype(np.float32)
                    adjusted[:, :, 2] *= r; adjusted[:, :, 1] *= g; adjusted[:, :, 0] *= b
                    
                    rgb_image = cv2.cvtColor(np.clip(adjusted, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)
                    Image.fromarray(rgb_image).save(file_path, quality=95 if file_path.lower().endswith(('.jpg','.jpeg')) else None)
                    messagebox.showinfo("Success", "Image saved")
                    
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to save image: {str(e)}")
    
    def update_image(self):
        if self.display_image is not None and self.original_highres is not None:
            r, g, b = [self.sliders[c].get() / 100.0 for c in ['Red','Green','Blue']]
            adjusted = self.display_image.astype(np.float32)
            adjusted[:, :, 2] *= r; adjusted[:, :, 1] *= g; adjusted[:, :, 0] *= b
            
            display_final = np.clip(adjusted, 0, 255).astype(np.uint8)
            
            # Update image display
            rgb_image = cv2.cvtColor(display_final, cv2.COLOR_BGR2RGB)
            img_tk = ImageTk.PhotoImage(Image.fromarray(rgb_image))
            self.img_label.configure(image=img_tk, text='')
            self.img_label.image = img_tk
            
            # Update histogram
            self.create_histogram(display_final)

if __name__ == "__main__":
    root = tk.Tk()
    app = SimpleRGBAdjuster(root)
    root.mainloop()