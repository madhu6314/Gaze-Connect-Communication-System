import cv2
import numpy as np
import dlib
from math import hypot
import time
import os
import subprocess
import platform

cap = cv2.VideoCapture(0)
board = np.zeros((300, 700), np.uint8)
board[:] = 255

detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")

# Keyboard settings
keyboard = np.zeros((800, 1000, 3), np.uint8)

# Define keyboard layout
keys_set = {
    0: "A", 1: "B", 2: "C", 3: "D", 4: "E", 5: "F", 6: "G", 7: "H", 8: "I", 9: "J",
    10: "K", 11: "L", 12: "M", 13: "N", 14: "O", 15: "P", 16: "Q", 17: "R", 18: "S", 19: "T",
    20: "U", 21: "V", 22: "W", 23: "X", 24: "Y", 25: "Z", 
    26: "0", 27: "1", 28: "2", 29: "3", 30: "4", 
    31: "5", 32: "6", 33: "7", 34: "8", 35: "9",
    36: "Space", 37: "Back", 38: "Clear", 39: "Submit", 40: "Exit"
}

def text_to_speech(text):
    """Convert text to speech using system commands"""
    try:
        if platform.system() == "Windows":
            # Windows - using SAPI.SpVoice
            import comtypes.client
            speaker = comtypes.client.CreateObject("SAPI.SpVoice")
            speaker.Speak(text)
        elif platform.system() == "Darwin":  # macOS
            subprocess.call(['say', text])
        else:  # Linux
            subprocess.call(['espeak', text])
    except Exception as e:
        print(f"Text-to-speech error: {e}")

def draw_letters(letter_index, letter_light):
    # Keys are arranged in a grid: 4 rows x 10 columns
    rows = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
            1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
            2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
            3, 3, 3, 3, 3, 3, 3, 3, 3, 3,
            4]
    
    columns = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9,
               0, 1, 2, 3, 4, 5, 6, 7, 8, 9,
               0, 1, 2, 3, 4, 5, 6, 7, 8, 9,
               0, 1, 2, 3, 4, 5, 6, 7, 8, 9,
               0]
    
    row = rows[letter_index]
    col = columns[letter_index]
    
    width = 100
    height = 80
    th = 2  # thickness
    
    x = col * width
    y = row * height
    
    if letter_light:
        cv2.rectangle(keyboard, (x + th, y + th), (x + width - th, y + height - th), (255, 255, 255), -1)
        text_color = (0, 0, 0)  # Black text on white background
    else:
        cv2.rectangle(keyboard, (x + th, y + th), (x + width - th, y + height - th), (51, 51, 51), -1)
        text_color = (255, 255, 255)  # White text on dark background
    
    # Text settings
    font_letter = cv2.FONT_HERSHEY_PLAIN
    font_scale = 2
    font_th = 2
    text_size = cv2.getTextSize(keys_set[letter_index], font_letter, font_scale, font_th)[0]
    width_text, height_text = text_size[0], text_size[1]
    text_x = int((width - width_text) / 2) + x
    text_y = int((height + height_text) / 2) + y
    
    cv2.putText(keyboard, keys_set[letter_index], (text_x, text_y), font_letter, font_scale, text_color, font_th)

def midpoint(p1, p2):
    return int((p1.x + p2.x)/2), int((p1.y + p2.y)/2)

font = cv2.FONT_HERSHEY_PLAIN

def get_blinking_ratio(eye_points, facial_landmarks):
    left_point = (facial_landmarks.part(eye_points[0]).x, facial_landmarks.part(eye_points[0]).y)
    right_point = (facial_landmarks.part(eye_points[3]).x, facial_landmarks.part(eye_points[3]).y)
    center_top = midpoint(facial_landmarks.part(eye_points[1]), facial_landmarks.part(eye_points[2]))
    center_bottom = midpoint(facial_landmarks.part(eye_points[5]), facial_landmarks.part(eye_points[4]))

    hor_line_lenght = hypot((left_point[0] - right_point[0]), (left_point[1] - right_point[1]))
    ver_line_lenght = hypot((center_top[0] - center_bottom[0]), (center_top[1] - center_bottom[1]))

    ratio = hor_line_lenght / ver_line_lenght
    return ratio

def eyes_contour_points(facial_landmarks):
    left_eye = []
    right_eye = []
    for n in range(36, 42):
        x = facial_landmarks.part(n).x
        y = facial_landmarks.part(n).y
        left_eye.append([x, y])
    for n in range(42, 48):
        x = facial_landmarks.part(n).x
        y = facial_landmarks.part(n).y
        right_eye.append([x, y])
    left_eye = np.array(left_eye, np.int32)
    right_eye = np.array(right_eye, np.int32)
    return left_eye, right_eye

def get_gaze_ratio(eye_points, facial_landmarks):
    left_eye_region = np.array([(facial_landmarks.part(eye_points[0]).x, facial_landmarks.part(eye_points[0]).y),
                                (facial_landmarks.part(eye_points[1]).x, facial_landmarks.part(eye_points[1]).y),
                                (facial_landmarks.part(eye_points[2]).x, facial_landmarks.part(eye_points[2]).y),
                                (facial_landmarks.part(eye_points[3]).x, facial_landmarks.part(eye_points[3]).y),
                                (facial_landmarks.part(eye_points[4]).x, facial_landmarks.part(eye_points[4]).y),
                                (facial_landmarks.part(eye_points[5]).x, facial_landmarks.part(eye_points[5]).y)], np.int32)

    height, width, _ = frame.shape
    mask = np.zeros((height, width), np.uint8)
    cv2.polylines(mask, [left_eye_region], True, 255, 2)
    cv2.fillPoly(mask, [left_eye_region], 255)
    eye = cv2.bitwise_and(gray, gray, mask=mask)

    min_x = np.min(left_eye_region[:, 0])
    max_x = np.max(left_eye_region[:, 0])
    min_y = np.min(left_eye_region[:, 1])
    max_y = np.max(left_eye_region[:, 1])

    gray_eye = eye[min_y: max_y, min_x: max_x]
    _, threshold_eye = cv2.threshold(gray_eye, 70, 255, cv2.THRESH_BINARY)
    height, width = threshold_eye.shape
    left_side_threshold = threshold_eye[0: height, 0: int(width / 2)]
    left_side_white = cv2.countNonZero(left_side_threshold)

    right_side_threshold = threshold_eye[0: height, int(width / 2): width]
    right_side_white = cv2.countNonZero(right_side_threshold)

    if left_side_white == 0:
        gaze_ratio = 1
    elif right_side_white == 0:
        gaze_ratio = 5
    else:
        gaze_ratio = left_side_white / right_side_white
    return gaze_ratio

# Counters
frames = 0
letter_index = 0
blinking_frames = 0
frames_to_blink = 6
frames_active_letter = 9

# Text settings
text = ""
selected = False
last_action_time = time.time()

while True:
    _, frame = cap.read()
    rows, cols, _ = frame.shape
    keyboard[:] = (26, 26, 26)
    frames += 1
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Draw a white space for loading bar
    frame[rows - 50: rows, 0: cols] = (255, 255, 255)

    # Face detection
    faces = detector(gray)
    for face in faces:
        landmarks = predictor(gray, face)

        left_eye, right_eye = eyes_contour_points(landmarks)

        # Detect blinking
        left_eye_ratio = get_blinking_ratio([36, 37, 38, 39, 40, 41], landmarks)
        right_eye_ratio = get_blinking_ratio([42, 43, 44, 45, 46, 47], landmarks)
        blinking_ratio = (left_eye_ratio + right_eye_ratio) / 2

        # Eyes color
        cv2.polylines(frame, [left_eye], True, (0, 0, 255), 2)
        cv2.polylines(frame, [right_eye], True, (0, 0, 255), 2)

        # Detect the blinking to select the key that is lighting up
        if blinking_ratio > 5:
            blinking_frames += 1
            frames -= 1

            # Show green eyes when closed
            cv2.polylines(frame, [left_eye], True, (0, 255, 0), 2)
            cv2.polylines(frame, [right_eye], True, (0, 255, 0), 2)

            # Typing letter
            if blinking_frames == frames_to_blink and not selected:
                selected = True
                current_key = keys_set[letter_index]
                
                if current_key == "Space":
                    text += " "
                elif current_key == "Back":
                    if len(text) > 0:
                        text = text[:-1]
                elif current_key == "Clear":
                    text = ""
                elif current_key == "Submit":
                    # Speak the text
                    if text:
                        text_to_speech(text)
                elif current_key == "Exit":
                    cap.release()
                    cv2.destroyAllWindows()
                    exit(0)
                else:
                    text += current_key
                
                blinking_frames = 0
        else:
            blinking_frames = 0
            selected = False

    # Display letters on the keyboard
    if frames == frames_active_letter:
        time.sleep(0.5)
        letter_index += 1
        frames = 0
    if letter_index == 41:
        letter_index = 0
        
    for i in range(41):
        if i == letter_index:
            
            light = True
        else:
            light = False
        draw_letters(i, light)

    # Show the text we're writing on the board
    board[:] = 255  # Clear the board
    cv2.putText(board, text, (10, 100), font, 2, 0, 3)

    # Blinking loading bar
    percentage_blinking = blinking_frames / frames_to_blink
    loading_x = int(cols * percentage_blinking)
    cv2.rectangle(frame, (0, rows - 50), (loading_x, rows), (51, 51, 51), -1)

    cv2.imshow("Frame", frame)
    cv2.imshow("Virtual keyboard", keyboard)
    cv2.imshow("Board", board)

    key = cv2.waitKey(1)
    if key == 27:
        break

cap.release()
cv2.destroyAllWindows()
