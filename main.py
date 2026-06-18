import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import sys
import os

class EyeControlSelector:
    def __init__(self, root):
        self.root = root
        self.root.title("Eye Control System Selector")
        self.root.geometry("600x400")
        self.root.configure(bg='#f0f0f0')
        
        # Center the window on screen
        self.center_window(600, 400)
        
        # Create main frame
        main_frame = ttk.Frame(root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Eye Control System", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, pady=(0, 20))
        
        # Description
        desc_text = "Please select an input method for the eye control system.\n\n" \
                   "The system will use your eye movements and blinks to interact with the selected interface."
        desc_label = ttk.Label(main_frame, text=desc_text, wraplength=500, justify=tk.CENTER)
        desc_label.grid(row=1, column=0, pady=(0, 30))
        
        # Button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, pady=20)
        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(1, weight=1)
        
        # Image-based button
        img_btn = ttk.Button(button_frame, text="Image-Based System", 
                            command=self.launch_image_based, width=20)
        img_btn.grid(row=0, column=0, padx=10, pady=10, ipady=10)
        
        # Keyboard-based button
        kb_btn = ttk.Button(button_frame, text="Keyboard-Based System", 
                           command=self.launch_keyboard_based, width=20)
        kb_btn.grid(row=0, column=1, padx=10, pady=10, ipady=10)
        
        # Instructions
        instructions = ttk.Label(main_frame, 
                                text="Instructions:\n1. Position yourself in front of the camera\n" \
                                     "2. The system will detect your eyes\n" \
                                     "3. Use eye movements and blinks to make selections",
                                justify=tk.LEFT)
        instructions.grid(row=3, column=0, pady=(20, 0))
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready to select an input method")
        status_bar = ttk.Label(root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
    def center_window(self, width, height):
        """Center the window on the screen"""
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        
        self.root.geometry(f"{width}x{height}+{x}+{y}")
    
    def launch_image_based(self):
        """Launch the image-based eye control system"""
        self.status_var.set("Launching Image-Based System...")
        self.root.update()
        
        try:
            # Check if the required files exist
            if not os.path.exists("shape_predictor_68_face_landmarks.dat"):
                messagebox.showerror("Error", "Required file not found: shape_predictor_68_face_landmarks.dat")
                self.status_var.set("Error: Required file not found")
                return
                
            if not os.path.exists("IMG"):
                messagebox.showerror("Error", "Image folder not found: IMG")
                self.status_var.set("Error: Image folder not found")
                return
                
            # Launch the image-based system
            subprocess.Popen([sys.executable, "gaze_image.py"])
            self.status_var.set("Image-Based System launched successfully")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to launch Image-Based System: {str(e)}")
            self.status_var.set(f"Error: {str(e)}")
    
    def launch_keyboard_based(self):
        """Launch the keyboard-based eye control system"""
        self.status_var.set("Launching Keyboard-Based System...")
        self.root.update()
        
        try:
            # Check if the required files exist
            if not os.path.exists("shape_predictor_68_face_landmarks.dat"):
                messagebox.showerror("Error", "Required file not found: shape_predictor_68_face_landmarks.dat")
                self.status_var.set("Error: Required file not found")
                return
                
            # Launch the keyboard-based system
            subprocess.Popen([sys.executable, "key_board.py"])
            self.status_var.set("Keyboard-Based System launched successfully")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to launch Keyboard-Based System: {str(e)}")
            self.status_var.set(f"Error: {str(e)}")

def main():
    root = tk.Tk()
    app = EyeControlSelector(root)
    root.mainloop()

if __name__ == "__main__":
    main()
