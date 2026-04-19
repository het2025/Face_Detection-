import cv2
import numpy as np
import os
import threading
from deepface import DeepFace

class FaceProcessor:
    def __init__(self):
        # Use 'alt2' - it is much more accurate than 'default'
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_alt2.xml')
        self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye_tree_eyeglasses.xml')
        
        self.known_faces_dir = "data/known_faces"
        if not os.path.exists(self.known_faces_dir):
            os.makedirs(self.known_faces_dir)
        
        self.prev_face = None
        self.smooth_factor = 0.4
        self.face_metadata = {"name": "Detecting...", "emotion": "N/A"}
        self.frame_count = 0
        self.recognition_frequency = 40 

    def analyze_mask_smart(self, face_img):
        """
        Smart Relative Analysis:
        Compares the forehead (Reference Skin) to the lower face (Potential Mask).
        If the color and texture differ significantly, it's a mask.
        """
        h, w, _ = face_img.shape
        if h < 50 or w < 50: return False
        
        # 1. Extract Forehead (Top 20% - always skin)
        forehead = face_img[int(h*0.1):int(h*0.25), int(w*0.25):int(w*0.75)]
        # 2. Extract Lower Face (Mouth area - potential mask)
        lower = face_img[int(h*0.65):int(h*0.9), int(w*0.2):int(w*0.8)]
        
        if forehead.size == 0 or lower.size == 0: return False
        
        # Calculate Color Statistics (LAB space is best for color distance)
        fh_lab = cv2.cvtColor(forehead, cv2.COLOR_BGR2LAB)
        lw_lab = cv2.cvtColor(lower, cv2.COLOR_BGR2LAB)
        
        fh_mean = np.mean(fh_lab, axis=(0, 1))
        lw_mean = np.mean(lw_lab, axis=(0, 1))
        
        # Color Distance (Delta E simplified)
        color_dist = np.linalg.norm(fh_mean[1:] - lw_mean[1:]) # Compare A and B channels
        
        # Calculate Texture Flatness (Masks are smooth, skin has pores/lines)
        fh_gray = cv2.cvtColor(forehead, cv2.COLOR_BGR2GRAY)
        lw_gray = cv2.cvtColor(lower, cv2.COLOR_BGR2GRAY)
        
        fh_var = np.var(fh_gray)
        lw_var = np.var(lw_gray)
        
        # Logic: A mask usually has a DIFFERENT color than the forehead 
        # OR it is UNNATURALLY smooth (low variance) compared to the forehead skin.
        is_mask = False
        if color_dist > 12: # Distinct color difference
            is_mask = True
        if lw_var < fh_var * 0.4 and lw_var < 100: # Significantly smoother than skin
            is_mask = True
            
        return is_mask

    def process_frame(self, frame):
        self.frame_count += 1
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        # Using subtle CLAHE for better feature extraction without noise
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        gray = clahe.apply(gray)
        
        # Primary detection
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 6, minSize=(120, 120))
        
        final_face = None
        is_masked = False

        if len(faces) > 0:
            final_face = sorted(faces, key=lambda f: f[2]*f[3], reverse=True)[0]
            is_masked = self.analyze_mask_smart(frame[final_face[1]:final_face[1]+final_face[3], 
                                                     final_face[0]:final_face[0]+final_face[2]])
        else:
            # Smart Eye-Pair Fallback (only triggers if eyes are clear)
            eyes = self.eye_cascade.detectMultiScale(gray, 1.1, 15)
            if len(eyes) >= 2:
                eyes = sorted(eyes, key=lambda e: e[0])
                for i in range(len(eyes)-1):
                    e1, e2 = eyes[i], eyes[i+1]
                    # Verify eye pair geometry
                    if abs(e1[1]-e2[1]) < e1[3]*0.4 and (e2[0]-e1[0]) < e1[2]*4:
                        w = int((e2[0]+e2[2]-e1[0]) * 2.2)
                        h = int(w * 1.3)
                        x = max(0, e1[0] - int(w*0.25))
                        y = max(0, e1[1] - int(h*0.3))
                        final_face = (x, y, w, h)
                        is_masked = True
                        break

        annotated_frame = frame.copy()
        
        if final_face is not None:
            x, y, w, h = final_face
            if self.prev_face is not None:
                x = int(self.prev_face[0]*0.5 + x*0.5)
                y = int(self.prev_face[1]*0.5 + y*0.5)
                w = int(self.prev_face[2]*0.5 + w*0.5)
                h = int(self.prev_face[3]*0.5 + h*0.5)
            self.prev_face = (x, y, w, h)

            # Visuals
            theme_color = (129, 255, 129) if is_masked else (129, 129, 255) # Green vs Red-ish
            cv2.rectangle(annotated_frame, (x, y), (x+w, y+h), theme_color, 2)
            
            # Header Label
            status = " [ MASKED ] " if is_masked else " [ NO MASK ] "
            (tw, th), _ = cv2.getTextSize(status, cv2.FONT_HERSHEY_DUPLEX, 0.6, 1)
            cv2.rectangle(annotated_frame, (x, y-th-15), (x+tw+10, y), theme_color, -1)
            cv2.putText(annotated_frame, status, (x+5, y-10), cv2.FONT_HERSHEY_DUPLEX, 0.6, (0,0,0), 1, cv2.LINE_AA)

            # Identity Analysis
            if self.frame_count % self.recognition_frequency == 1:
                crop = frame[max(0, y):y+h, max(0, x):x+w]
                if crop.size > 0:
                    threading.Thread(target=self._run_recognition, args=(crop.copy(),), daemon=True).start()

            # ID Footer
            id_text = f"SECURED ID: {self.face_metadata['name']}"
            cv2.putText(annotated_frame, id_text, (x, y+h+25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, theme_color, 2)
        else:
            self.prev_face = None

        return annotated_frame

    def _run_recognition(self, face_roi):
        try:
            if any(f.endswith(('.jpg','.png')) for f in os.listdir(self.known_faces_dir)):
                df = DeepFace.find(face_roi, db_path=self.known_faces_dir, 
                                   detector_backend='opencv', enforce_detection=False, silent=True)
                if len(df) > 0 and not df[0].empty:
                    self.face_metadata["name"] = os.path.basename(df[0]['identity'][0]).split('.')[0]
                else:
                    self.face_metadata["name"] = "Unknown"
        except: pass

    def register_face(self, frame, name):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 5)
        if len(faces) > 0:
            x, y, w, h = sorted(faces, key=lambda f: f[2]*f[3], reverse=True)[0]
            cv2.imwrite(os.path.join(self.known_faces_dir, f"{name}.jpg"), frame[y:y+h, x:x+w])
            return True
        return False
