# 💠 VisionAI: Advanced Biometric Intelligence

![Python](https://img.shields.io/badge/Python-3.13-blue?style=for-the-badge&logo=python)
![PyQt6](https://img.shields.io/badge/UI-PyQt6-indigo?style=for-the-badge&logo=qt)
![OpenCV](https://img.shields.io/badge/Engine-OpenCV-green?style=for-the-badge&logo=opencv)
![DeepFace](https://img.shields.io/badge/AI-DeepFace-red?style=for-the-badge)

VisionAI is a professional-grade desktop intelligence suite designed for real-time face analysis. Built with a high-performance Python backend and a vibrant modern interface, it delivers enterprise-level accuracy in face detection, identity securing, and smart mask analysis.

---

## ✨ Key Features

*   **🛡️ Smart Mask Detection:** Uses our proprietary "Smart Relative Analysis" to compare forehead skin vs. lower-face texture, detecting masks accurately in any lighting without false positives.
*   **👤 Identity Securing:** Register your identity with a single click. The neural engine recognizes you in subsequent frames, even if you are wearing a mask.
*   **🎨 Premium Bright UI:** A stunning indigo and emerald aesthetic featuring neumorphic shadows, responsive dashboard cards, and "Glassmorphism" elements.
*   **⚡ Optimized Engine:** Multi-threaded architecture ensures zero camera lag, with asynchronous AI processing for a smooth 30+ FPS experience.
*   **🔒 Privacy First:** All identity data is stored locally in your `data/` folder and is automatically excluded from version control for maximum security.

---

## 🚀 Getting Started

### 1. Prerequisites
Ensure you have **Python 3.10+** (Optimized for Python 3.13) installed on your system.

### 2. Installation
Clone the repository and install the dependencies:
```bash
pip install -r requirements.txt
```

### 3. Launching the System
```bash
python app.py
```

---

## 🛠️ How to Use

1.  **Launch Engine:** Click the **Indigo "LAUNCH ENGINE"** button to start the live biometric feed.
2.  **Registration:**
    *   Enter a name in the "Full Name..." input box.
    *   Look directly at the camera.
    *   Click **CAPTURE & SECURE**. 
    *   The system will immediately "lock in" your identity.
3.  **Real-Time Analysis:**
    *   **Red Box:** System detects a face but NO mask is detected.
    *   **Green Box:** System detects a face and confirms a MASK is being worn.
4.  **Halt System:** Click the **Rose "HALT SYSTEM"** button to safely disconnect camera resources.

---

## 🧠 Technical Intelligence

The system utilizes a dual-cascade approach for maximum reliability:
*   **Primary:** `haarcascade_frontalface_alt2` for high-precision face geometry.
*   **Fallback:** `haarcascade_eye_tree_eyeglasses` to maintain tracking when the mouth and nose are covered by a mask.
*   **Texture Analysis:** Calculates the variance gap between skin and synthetic mask materials to distinguish between them intelligently.

---

## 📄 License
Distributed under the MIT License. See `LICENSE` for more information.

---
*Built with precision and care for the next generation of biometric intelligence.*
