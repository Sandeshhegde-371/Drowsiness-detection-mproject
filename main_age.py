import sys
import os
from glob import glob
import PySide6
from PySide6 import QtWidgets, QtCore, QtGui
from PySide6.QtWidgets import QMainWindow, QFileDialog, QMessageBox, QApplication, QPushButton
from PySide6.QtCore import QDir, QTimer, Slot
from PySide6.QtGui import QPixmap, QImage
from ui_mainwindow import Ui_MainWindow
import cv2
import myframe
import age.age_detection as age
from playsound import playsound
from email_alert import send_email_alert
import time

# -------------------------
# Drowsiness thresholds
# -------------------------
EYE_AR_THRESH = 0.3          # from your EAR logs (open ~0.30, closed ~0.17)
EYE_AR_CONSEC_FRAMES = 2      # blink duration (frames)

MAR_THRESH = 0.6              # from your MAR logs
MOUTH_AR_CONSEC_FRAMES = 5    # yawn duration (frames)

# Sleep detection: continuous eyes-closed frames
SLEEP_COUNTER = 0
SLEEP_CONSEC_FRAMES = 30      # ~2 seconds if ~30 FPS; adjust as needed

age_flag = True
age_value = 0

# Blink / yawn counters
COUNTER = 0
TOTAL = 0
mCOUNTER = 0
mTOTAL = 0
ActionCOUNTER = 0

# PERCLOS rolling window
Roll = 0
Rolleye = 0
Rollmouth = 0

fatigue_start_time = None     # used to require fatigue >= 8 seconds


class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super(MainWindow, self).__init__()
        self.setupUi(self)
        self.f_type = 0

    def window_init(self):
        # Main status text
        self.label.setText("please turn on the camera")

        # Fatigue / counters
        self.label_2.setText("Fatigue detection:")
        self.label_3.setText("Number of blinks: 0")
        self.label_4.setText("Number of yawns: 0")

        # Behaviour titles
        self.behTitle.setText("Behavior detection")

        self.label_9.setText("Are there distracting behaviors")
        self.label_10.setText("Is it fatigued")

        # Menu
        self.menu.setTitle("Open")
        self.actionOpen_camera.setText("turn on the camera")
        self.actionOpen_camera.triggered.connect(CamConfig_init)

        self.label.setScaledContents(True)


class CamConfig:
    def __init__(self):
        Ui_MainWindow.printf(window, "Opening camera please wait...")
        age_value = age.main()
        print("age value:", age_value)
        if age_value > 0 and age_value < 18:
            # under age, stop
            Ui_MainWindow.printf(window, "Under age detected!")
            return
        else:
            Ui_MainWindow.printf(window, "Welcome")
            self.v_timer = QTimer()
            self.cap = cv2.VideoCapture(0)
            if not self.cap:
                Ui_MainWindow.printf(window, "Failed to open camera")
                return
            self.v_timer.start(20)
            self.v_timer.timeout.connect(self.show_pic)
            Ui_MainWindow.printf(window, "Loading is successful, start running the program")
            Ui_MainWindow.printf(window, "")
            Ui_MainWindow.printf(window, "Start fatigue detection...")
            window.statusbar.showMessage("using camera...")

    def sound_alarm(self):
        try:
            playsound('preview.mp3')  # or full absolute path
        except Exception as e:
            Ui_MainWindow.printf(window, f"Alarm sound error: {e}")

    def show_pic(self):
        global EYE_AR_THRESH, EYE_AR_CONSEC_FRAMES, MAR_THRESH, MOUTH_AR_CONSEC_FRAMES
        global COUNTER, TOTAL, mCOUNTER, mTOTAL, ActionCOUNTER
        global Roll, Rolleye, Rollmouth, fatigue_start_time, SLEEP_COUNTER

        success, frame = self.cap.read()
        if not success or frame is None:
            Ui_MainWindow.printf(window, "Failed to read frame from camera")
            return

        ret, frame = myframe.frametest(frame)
        lab, eye, mouth = ret

        # -------------------------------
        # Behaviour: phone / smoke / drink
        # -------------------------------
        ActionCOUNTER += 1
        for i in lab:
            if i == "phone" or i == "cell phone":
                window.label_6.setText("<font color=red>using mobile phone</font>")
                window.label_9.setText("<font color=red>please don't be distracted</font>")
                ActionCOUNTER -= 1
            elif i == "smoke":
                window.label_7.setText("<font color=red>smoking</font>")
                window.label_9.setText("<font color=red>please don't be distracted</font>")
                ActionCOUNTER -= 1
            elif i == "drink" or i == "bottle" or i == "cup":
                window.label_8.setText("<font color=red>drinking water</font>")
                window.label_9.setText("<font color=red>please don't be distracted</font>")
                ActionCOUNTER -= 1

        if ActionCOUNTER >= 2:
            window.label_6.setText("cell phone")
            window.label_7.setText("smoke")
            window.label_8.setText("Drinking water")
            window.label_9.setText("")
            ActionCOUNTER = 0

        # -------------------------------
        # Helper: trigger alarm + email
        # -------------------------------
        def trigger_alert(reason_text: str):
            """Play sound and send email once per event."""
            Ui_MainWindow.printf(window, reason_text)
            self.sound_alarm()
            send_email_alert(
                subject="Fatigue / Sleep Detected - Alert!",
                body=reason_text + "\nImmediate action recommended!",
                to_email="sandesh66622@gmail.com"
            )
            Ui_MainWindow.printf(window, "")

        # -------------------------------
        # Blink + eye-closure / sleep logic
        # -------------------------------
        THREE_SEC_FRAMES = 50  # ~3 seconds at 30 FPS

        if eye < EYE_AR_THRESH:
            COUNTER += 1
            Rolleye += 1
            SLEEP_COUNTER += 1
        else:
            if COUNTER >= EYE_AR_CONSEC_FRAMES:
                TOTAL += 1
                window.label_3.setText("Number of blinks:" + str(TOTAL))
            COUNTER = 0
            # only reset SLEEP_COUNTER if eyes reopen and mouth not in big yawn
            if mouth <= MAR_THRESH:
                SLEEP_COUNTER = 0

        # -------------------------------
        # Yawn counting + continuous-yawn sleep logic
        # -------------------------------
        if mouth > MAR_THRESH:
            mCOUNTER += 1
            Rollmouth += 1
        else:
            if mCOUNTER >= MOUTH_AR_CONSEC_FRAMES:
                mTOTAL += 1
                window.label_4.setText("Number of yawns:" + str(mTOTAL))
            mCOUNTER = 0

        # treat continuous big yawn as sleep trigger too
        continuous_sleep_frames = max(SLEEP_COUNTER, mCOUNTER)

        # If eyes closed or yawn held ≥ 3s: sleep alert
        if continuous_sleep_frames >= THREE_SEC_FRAMES:
            window.label_10.setText("<font color=red>sleep (eyes/yawn ≥ 3s)</font>")
            # trigger alert once, then reset counters so it doesn't spam every frame
            trigger_alert("Driver appears to be sleeping (eyes closed or yawning for ≥ 6 seconds).")
            SLEEP_COUNTER = 0
            mCOUNTER = 0

        # -------------------------------
        # Show frame
        # -------------------------------
        show = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        showImage = QImage(show.data, show.shape[1], show.shape[0], QImage.Format_RGB888)
        window.label.setPixmap(QPixmap.fromImage(showImage))

        # -------------------------------
        # PERCLOS (long-term fatigue)
        # -------------------------------
        Roll += 1
        if Roll == 5:
            perclos = (Rolleye / Roll) + (Rollmouth / Roll) * 0.2
            Ui_MainWindow.printf(window, "Over the past 50 frames, the Perclos score was" + str(round(perclos, 3)))

            now = time.time()
            FATIGUE_PERCLOS_THRESH = 0.2
            FATIGUE_MIN_DURATION = 5.0

            if perclos > FATIGUE_PERCLOS_THRESH:
                if fatigue_start_time is None:
                    fatigue_start_time = now
                elif (now - fatigue_start_time) >= FATIGUE_MIN_DURATION:
                    # Long-term fatigue alert
                    window.label_10.setText("<font color=red>fatigue! ! !</font>")
                    trigger_alert("Driver appears drowsy or fatigued for over 10 seconds.")
                    fatigue_start_time = None
            else:
                fatigue_start_time = None
                # only overwrite if not currently marked as sleep
                if continuous_sleep_frames < THREE_SEC_FRAMES:
                    Ui_MainWindow.printf(window, "currently awake")
                    window.label_10.setText("wide awake")
                    Ui_MainWindow.printf(window, "")

            Roll = 0
            Rolleye = 0
            Rollmouth = 0
            Ui_MainWindow.printf(window, "Restart fatigue detection...")




def CamConfig_init():
    window.f_type = CamConfig()


if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.window_init()
    window.show()
    sys.exit(app.exec_())
