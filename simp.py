import cv2
import numpy as np
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import matplotlib.pyplot as plt
from io import BytesIO

class SimpleRGBAdjuster:
    def __init__(self, root):
        self.root = root
        self.root.title("RGB Adjuster with Histogram")
        self.root.geometry("800x700")
        self.root.configure(bg='#f0f0f0')
        
        self.original_highres = None
        self.display_image = None
        
        self.create_widgets()
    
    def create_widgets(self):
        tk.Label(self.root, text="RGB Color Adjuster", font=('Arial', 18, 'bold'), 
                bg='#f0f0f0', fg='#333333').pack(pady=10)
        
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(pady=10, padx=20, fill='both', expand=True)
        
        self.img_frame = tk.Frame(main_frame, bg='white', relief='sunken', bd=2, width=380, height=380)
        self.img_frame.pack(side='left', padx=10, fill='both', expand=True)
        self.img_frame.pack_propagate(False)
        
        self.img_label = tk.Label(self.img_frame, text="No image loaded\nClick 'Load Image' to start", 
                                 bg='white', fg='gray', font=('Arial', 10))
        self.img_label.pack(expand=True)
        
        self.hist_frame = tk.Frame(main_frame, bg='white', relief='sunken', bd=2, width=380, height=380)
        self.hist_frame.pack(side='right', padx=10, fill='both', expand=True)
        self.hist_frame.pack_propagate(False)
        
        self.hist_label = tk.Label(self.hist_frame, text="Histogram will appear here",
                                   bg='white', fg='gray')
        self.hist_label.pack(expand=True)
        
        slider_frame = tk.LabelFrame(self.root, text="Adjust Colors", font=('Arial', 11, 'bold'),
                                    bg='#f0f0f0', fg='#333333')
        slider_frame.pack(pady=5, padx=20, fill='x')
        
        self.sliders = {}
        for color in ['Red', 'Green', 'Blue']:
            frame = tk.Frame(slider_frame, bg='#f0f0f0')
            frame.pack(fill='x', pady=3)
            
            tk.Label(frame, text=color, width=8, anchor='w', font=('Arial', 10, 'bold'),
                     fg='black', bg='#f0f0f0').pack(side='left')
            
            var = tk.DoubleVar(value=100)
            tk.Scale(frame, from_=0, to=200, orient='horizontal', variable=var, 
                    showvalue=True, length=500, command=lambda x: self.update_image()
                   ).pack(side='left', fill='x', expand=True, padx=5)
            self.sliders[color] = var
        
        btn_frame = tk.Frame(self.root, bg='#f0f0f0')
        btn_frame.pack(pady=10)
        
        for text, cmd in [("Load Image", self.load_image),
                          ("Reset", self.reset),
                          ("Save", self.save_image)]:
            tk.Button(btn_frame, text=text, command=cmd,
                      font=('Arial', 11, 'bold'),
                      padx=20, pady=10).pack(side='left', padx=12)
    
    def load_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp")])
        if file_path and (img := cv2.imread(file_path)) is not None:
            self.original_highres = img
            h, w = img.shape[:2]
            scale = min(380 / w, 380 / h)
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
            
            rgb_image = cv2.cvtColor(np.clip(adjusted, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)
            img_tk = ImageTk.PhotoImage(Image.fromarray(rgb_image))
            self.img_label.configure(image=img_tk, text='')
            self.img_label.image = img_tk
            self.update_histogram(rgb_image)
    
    def update_histogram(self, img_rgb):
        plt.figure(figsize=(3.8,3.2), dpi=100)
        for i, col in enumerate(['r','g','b']):
            hist = cv2.calcHist([img_rgb],[i],None,[256],[0,256])
            plt.plot(hist, color=col)
            plt.xlim([0,256])
        plt.tight_layout()
        
        buf = BytesIO()
        plt.savefig(buf, format='png')
        plt.close()
        buf.seek(0)
        hist_img = Image.open(buf)
        hist_tk = ImageTk.PhotoImage(hist_img)
        
        self.hist_label.configure(image=hist_tk, text='')
        self.hist_label.image = hist_tk

if __name__ == "__main__":
    root = tk.Tk()
    app = SimpleRGBAdjuster(root)
    root.mainloop()
