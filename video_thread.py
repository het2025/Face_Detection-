import cv2
from PyQt6.QtCore import QThread, pyqtSignal, Qt
from PyQt6.QtGui import QImage
import time
from processor import FaceProcessor

class VideoThread(QThread):
    change_pixmap_signal = pyqtSignal(QImage)
    status_signal = pyqtSignal(str)
    registration_result_signal = pyqtSignal(bool, str) # success, message

    def __init__(self):
        super().__init__()
        self._run_flag = True
        self.processor = FaceProcessor()
        self.camera_index = 0
        self._registration_name = None # Flag/Buffer for registration

    def run(self):
        # capture from web cam
        cap = cv2.VideoCapture(self.camera_index)
        if not cap.isOpened():
            self.status_signal.emit("Error: Could not open camera.")
            return

        self.status_signal.emit("Camera started.")
        
        while self._run_flag:
            ret, cv_img = cap.read()
            if ret:
                # Check if we need to register a face from this frame
                if self._registration_name is not None:
                    success = self.processor.register_face(cv_img, self._registration_name)
                    name = self._registration_name
                    self._registration_name = None # Reset
                    self.registration_result_signal.emit(success, name)

                # Process frame for display
                processed_img = self.processor.process_frame(cv_img)
                
                # Convert to Qt format
                rgb_image = cv2.cvtColor(processed_img, cv2.COLOR_BGR2RGB)
                h, w, ch = rgb_image.shape
                bytes_per_line = ch * w
                convert_to_Qt_format = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
                p = convert_to_Qt_format.scaled(800, 600, Qt.AspectRatioMode.KeepAspectRatio)
                self.change_pixmap_signal.emit(p)
            else:
                self.status_signal.emit("Error: Could not read frame.")
                break
        
        cap.release()
        self.status_signal.emit("Camera stopped.")

    def stop(self):
        """Sets run flag to False and waits for thread to finish"""
        self._run_flag = False
        self.wait()

    def request_registration(self, name):
        """Triggers the thread to use the next available frame for registration"""
        self._registration_name = name
