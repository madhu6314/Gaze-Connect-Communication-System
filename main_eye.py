import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import sys
import os
import cv2
import numpy as np
import dlib
from math import hypot
import threading
import time
import matplotlib
matplotlib.use("Agg")
class EyeControlSelector:
    def __init__(self, root):
        self.root = root
        self.root.title("Eye Control System Selector")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')
        
        # Center the window on screen
        self.center_window(800, 600)
        
        # Initialize camera and face detection
        self.cap = cv2.VideoCapture(0)
        self.detector = dlib.get_frontal_face_detector()
        
        # Check if predictor file exists
        if not os.path.exists("shape_predictor_68_face_landmarks.dat"):
            messagebox.showerror("Error", "Required file not found: shape_predictor_68_face_landmarks.dat")
            self.root.destroy()
            return
            
        self.predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")
        
        # Eye control variables
        self.blinking_frames = 0
        self.frames_to_blink = 6
        self.current_selection = 0  # 0 for image-based, 1 for keyboard-based
        self.selection_confirmed = False
        self.exit_requested = False
        
        # Create main frame
        main_frame = ttk.Frame(root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Eye Control System Selector", 
                               font=("Arial", 20, "bold"))
        title_label.grid(row=0, column=0, pady=(0, 20))
        
        # Description
        desc_text = "Please select an input method using your eye blinks.\n\n" \
                   "Blink to highlight options, and hold blink to select.\n" \
                   "The highlighted option will be selected automatically after 3 seconds."
        desc_label = ttk.Label(main_frame, text=desc_text, wraplength=700, justify=tk.CENTER,
                              font=("Arial", 12))
        desc_label.grid(row=1, column=0, pady=(0, 30))
        
        # Selection frame
        self.selection_frame = ttk.Frame(main_frame)
        self.selection_frame.grid(row=2, column=0, pady=20)
        self.selection_frame.columnconfigure(0, weight=1)
        self.selection_frame.columnconfigure(1, weight=1)
        
        # Image-based button
        self.img_btn = ttk.Button(self.selection_frame, text="Image-Based System", 
                                 command=self.launch_image_based, width=25)
        self.img_btn.grid(row=0, column=0, padx=20, pady=20, ipady=15)
        
        # Keyboard-based button
        self.kb_btn = ttk.Button(self.selection_frame, text="Keyboard-Based System", 
                                command=self.launch_keyboard_based, width=25)
        self.kb_btn.grid(row=0, column=1, padx=20, pady=20, ipady=15)
        
        # Highlight the first option initially
        self.highlight_selection(0)
        
        # Countdown label
        self.countdown_var = tk.StringVar()
        self.countdown_var.set("")
        countdown_label = ttk.Label(main_frame, textvariable=self.countdown_var, 
                                   font=("Arial", 14, "bold"))
        countdown_label.grid(row=3, column=0, pady=(10, 0))
        
        # Instructions
        instructions = ttk.Label(main_frame, 
                                text="Instructions:\n1. Position yourself in front of the camera\n" \
                                     "2. The system will detect your eyes automatically\n" \
                                     "3. Blink to switch between options\n" \
                                     "4. Hold blink for 2 seconds to confirm selection",
                                justify=tk.LEFT, font=("Arial", 10))
        instructions.grid(row=4, column=0, pady=(20, 0))
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Detecting eyes... Please position yourself in front of the camera")
        status_bar = ttk.Label(root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # Start eye tracking in a separate thread
        self.eye_tracking_thread = threading.Thread(target=self.eye_tracking_loop, daemon=True)
        self.eye_tracking_thread.start()
        
        # Start countdown timer
        self.countdown_timer()
        
        # Handle window close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def center_window(self, width, height):
        """Center the window on the screen"""
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        
        self.root.geometry(f"{width}x{height}+{x}+{y}")
    
    def highlight_selection(self, selection):
        """Highlight the current selection"""
        self.current_selection = selection
        
        if selection == 0:  # Image-based
            self.img_btn.configure(style="Selected.TButton")
            self.kb_btn.configure(style="TButton")
        else:  # Keyboard-based
            self.img_btn.configure(style="TButton")
            self.kb_btn.configure(style="Selected.TButton")
    
    def countdown_timer(self):
        """Countdown timer for automatic selection"""
        if self.selection_confirmed or self.exit_requested:
            return
            
        # Update countdown display
        self.countdown_var.set(f"Auto-selecting in: 3 seconds")
        
        # Schedule the selection after 3 seconds
        self.root.after(3000, self.auto_select)
    
    def auto_select(self):
        """Automatically select the current option after countdown"""
        if not self.selection_confirmed and not self.exit_requested:
            self.confirm_selection()
    
    def confirm_selection(self):
        """Confirm the current selection"""
        self.selection_confirmed = True
        self.countdown_var.set("Selection confirmed! Launching system...")
        
        if self.current_selection == 0:
            self.launch_image_based()
        else:
            self.launch_keyboard_based()
    
    def launch_image_based(self):
        """Launch the image-based eye control system"""
        self.status_var.set("Launching Image-Based System...")
        self.root.update()
        
        try:
            if not os.path.exists("IMG"):
                messagebox.showerror("Error", "Image folder not found: IMG")
                self.status_var.set("Error: Image folder not found")
                return
                
            # Release camera before launching new process
            self.cap.release()
            
            # Launch the image-based system
            subprocess.Popen([sys.executable, "gaze_image.py"])
            self.status_var.set("Image-Based System launched successfully")
            self.root.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to launch Image-Based System: {str(e)}")
            self.status_var.set(f"Error: {str(e)}")
    
    def launch_keyboard_based(self):
        """Launch the keyboard-based eye control system"""
        self.status_var.set("Launching Keyboard-Based System...")
        self.root.update()
        
        try:
            # Release camera before launching new process
            self.cap.release()
            
            # Launch the keyboard-based system
            subprocess.Popen([sys.executable, "key_board.py"])
            self.status_var.set("Keyboard-Based System launched successfully")
            self.root.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to launch Keyboard-Based System: {str(e)}")
            self.status_var.set(f"Error: {str(e)}")
    
    def midpoint(self, p1, p2):
        return int((p1.x + p2.x)/2), int((p1.y + p2.y)/2)
    
    def get_blinking_ratio(self, eye_points, facial_landmarks):
        left_point = (facial_landmarks.part(eye_points[0]).x, facial_landmarks.part(eye_points[0]).y)
        right_point = (facial_landmarks.part(eye_points[3]).x, facial_landmarks.part(eye_points[3]).y)
        center_top = self.midpoint(facial_landmarks.part(eye_points[1]), facial_landmarks.part(eye_points[2]))
        center_bottom = self.midpoint(facial_landmarks.part(eye_points[5]), facial_landmarks.part(eye_points[4]))

        hor_line_lenght = hypot((left_point[0] - right_point[0]), (left_point[1] - right_point[1]))
        ver_line_lenght = hypot((center_top[0] - center_bottom[0]), (center_top[1] - center_bottom[1]))

        ratio = hor_line_lenght / ver_line_lenght
        return ratio
    
    def eye_tracking_loop(self):
        """Main loop for eye tracking"""
        while not self.exit_requested and self.cap.isOpened():
            try:
                _, frame = self.cap.read()
                if frame is None:
                    continue
                    
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = self.detector(gray)
                
                if len(faces) == 0:
                    self.status_var.set("No face detected. Please position yourself in front of the camera")
                    continue
                    
                self.status_var.set("Face detected. Blink to select options")
                
                for face in faces:
                    landmarks = self.predictor(gray, face)
                    
                    # Detect blinking
                    left_eye_ratio = self.get_blinking_ratio([36, 37, 38, 39, 40, 41], landmarks)
                    right_eye_ratio = self.get_blinking_ratio([42, 43, 44, 45, 46, 47], landmarks)
                    blinking_ratio = (left_eye_ratio + right_eye_ratio) / 2
                    
                    # Detect blink
                    if blinking_ratio > 4.5:  # Threshold for blink detection
                        self.blinking_frames += 1
                    else:
                        if self.blinking_frames > 3:  # Short blink detected
                            # Switch selection
                            new_selection = 1 - self.current_selection  # Toggle between 0 and 1
                            self.root.after(0, self.highlight_selection, new_selection)
                            self.root.after(0, self.countdown_timer)  # Reset countdown
                            
                        self.blinking_frames = 0
                    
                    # Long blink detection for confirmation
                    if self.blinking_frames >= self.frames_to_blink and not self.selection_confirmed:
                        self.root.after(0, self.confirm_selection)
                        break
                
                # Small delay to prevent high CPU usage
                time.sleep(0.05)
                
            except Exception as e:
                print(f"Error in eye tracking: {e}")
                time.sleep(1)
    
    def on_closing(self):
        """Handle window closing"""
        self.exit_requested = True
        if self.cap.isOpened():
            self.cap.release()
        self.root.destroy()

def main():
    root = tk.Tk()
    
    # Create a style for selected button
    style = ttk.Style()
    style.configure("Selected.TButton", background="#4CAF50", foreground="white", font=('Arial', 12, 'bold'))
    style.configure("TButton", font=('Arial', 12))
    
    app = EyeControlSelector(root)
    root.mainloop()

if __name__ == "__main__":
    main()
