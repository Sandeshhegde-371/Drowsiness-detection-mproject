from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *


class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1220, 680)

        # Window background – gradient like a modern web hero section
        MainWindow.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #020617,
                    stop:0.4 #0f172a,
                    stop:1 #111827
                );
                color: #f9fafb;
                font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, "Roboto", sans-serif;
            }
            QLabel {
                color: #e5e7eb;
                font-size: 14px;
            }
            QLabel[role="title"] {
                font-size: 22px;
                font-weight: 800;
                letter-spacing: 1px;
            }
            QLabel[role="section"] {
                font-size: 13px;
                font-weight: 600;
                color: #9ca3af;
                text-transform: uppercase;
            }
            QTextBrowser {
                background-color: rgba(15,23,42,0.8);
                color: #a5f3fc;
                font-family: Consolas, monospace;
                font-size: 12px;
                border-radius: 14px;
                padding: 10px;
                border: 1px solid rgba(148,163,184,0.4);
            }
            QMenuBar {
                background-color: transparent;
                color: #e5e7eb;
            }
            QMenuBar::item {
                padding: 4px 10px;
            }
            QMenuBar::item:selected {
                background-color: rgba(148,163,184,0.2);
                border-radius: 6px;
            }
            QMenu {
                background-color: #020617;
                color: #e5e7eb;
                border: 1px solid #1f2937;
            }
            QMenu::item:selected {
                background-color: #111827;
            }
            QStatusBar {
                background-color: transparent;
                color: #9ca3af;
            }
            QPushButton#primaryButton {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #22c55e,
                    stop:1 #a855f7
                );
                border-radius: 18px;
                padding: 8px 18px;
                color: white;
                font-weight: 600;
            }
            QPushButton#primaryButton:hover {
                filter: brightness(1.1);
            }
            QPushButton#ghostButton {
                background-color: transparent;
                border-radius: 18px;
                padding: 8px 18px;
                border: 1px solid rgba(148,163,184,0.5);
                color: #e5e7eb;
                font-weight: 500;
            }
            QPushButton#ghostButton:hover {
                background-color: rgba(148,163,184,0.15);
            }
            QFrame#glassCard {
                background-color: rgba(15,23,42,0.85);
                border-radius: 20px;
                border: 1px solid rgba(148,163,184,0.35);
            }
        """)

        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.mainLayout = QVBoxLayout(self.centralwidget)
        self.mainLayout.setContentsMargins(18, 14, 18, 14)
        self.mainLayout.setSpacing(12)

        # Top bar
        self.topBar = QHBoxLayout()
        self.topBar.setSpacing(10)

        self.appTitle = QLabel("Driver Monitoring Studio")
        self.appTitle.setProperty("role", "title")
        self.topBar.addWidget(self.appTitle)

        self.topSubtitle = QLabel("Real‑time fatigue • behavior • posture")
        self.topSubtitle.setStyleSheet("color:#9ca3af; font-size:12px;")
        self.topBar.addWidget(self.topSubtitle)
        self.topBar.addStretch(1)

        self.btnStart = QPushButton("Start camera")
        self.btnStart.setObjectName("primaryButton")
        self.btnStop = QPushButton("Stop")
        self.btnStop.setObjectName("ghostButton")
        self.topBar.addWidget(self.btnStart)
        self.topBar.addWidget(self.btnStop)

        self.mainLayout.addLayout(self.topBar)

        # Middle layout: camera card + info card
        self.middleLayout = QHBoxLayout()
        self.middleLayout.setSpacing(16)

        # ---- Camera card ----
        self.videoCard = QFrame(self.centralwidget)
        self.videoCard.setObjectName("glassCard")
        self.videoLayout = QVBoxLayout(self.videoCard)
        self.videoLayout.setContentsMargins(14, 14, 14, 14)
        self.videoLayout.setSpacing(8)

        self.label = QLabel(self.videoCard)
        self.label.setMinimumSize(QSize(780, 480))
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setStyleSheet("""
            QLabel {
                background-color: #020617;
                border-radius: 16px;
                border: 1px solid rgba(15,23,42,0.9);
            }
        """)
        self.videoLayout.addWidget(self.label)

        self.fpsLabel = QLabel(" ")
        self.fpsLabel.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.fpsLabel.setStyleSheet("color:#fb7185; font-weight:600;")
        self.videoLayout.addWidget(self.fpsLabel)

        self.middleLayout.addWidget(self.videoCard, stretch=3)

        # ---- Info card ----
        self.infoCard = QFrame(self.centralwidget)
        self.infoCard.setObjectName("glassCard")
        self.infoLayout = QVBoxLayout(self.infoCard)
        self.infoLayout.setContentsMargins(14, 14, 14, 14)
        self.infoLayout.setSpacing(10)

        self.statusTitle = QLabel("Driver status")
        self.statusTitle.setProperty("role", "section")
        self.infoLayout.addWidget(self.statusTitle)

        # Fatigue row
        row1 = QHBoxLayout()
        self.label_2 = QLabel("Fatigue detection")
        self.label_2.setProperty("role", "section")
        self.label_10 = QLabel("Is it fatigued")
        self.label_10.setStyleSheet("color:#38bdf8; font-weight:700;")
        row1.addWidget(self.label_2)
        row1.addStretch(1)
        row1.addWidget(self.label_10)
        self.infoLayout.addLayout(row1)

        # Blinks / yawns
        row2 = QHBoxLayout()
        self.label_3 = QLabel("Number of blinks: 0")
        self.label_3.setStyleSheet("color:#e5e7eb; font-weight:500;")
        self.label_4 = QLabel("Number of yawns: 0")
        self.label_4.setStyleSheet("color:#a5b4fc; font-weight:600;")
        row2.addWidget(self.label_3)
        row2.addStretch(1)
        row2.addWidget(self.label_4)
        self.infoLayout.addLayout(row2)

        # Behavior header
        self.behTitle = QLabel("Behavior detection")
        self.behTitle.setProperty("role", "section")
        self.infoLayout.addWidget(self.behTitle)

        # Behavior pills
        pillRow = QHBoxLayout()
        self.label_6 = QLabel("cell phone")
        self.label_7 = QLabel("smokes")
        self.label_8 = QLabel("Drink water")
        for lbl in (self.label_6, self.label_7, self.label_8):
            lbl.setStyleSheet("""
                color:#f9fafb;
                background-color: rgba(236,72,153,0.16);
                border-radius: 999px;
                padding:4px 10px;
                font-size:12px;
                font-weight:600;
            """)
            pillRow.addWidget(lbl)
        self.infoLayout.addLayout(pillRow)

        # Distracting behavior text
        self.label_9 = QLabel("Are there distracting behaviors")
        self.label_9.setWordWrap(True)
        self.label_9.setStyleSheet("color:#e5e7eb; font-size:12px;")
        self.infoLayout.addWidget(self.label_9)

        # Log title
        self.logTitle = QLabel("Event log")
        self.logTitle.setProperty("role", "section")
        self.infoLayout.addWidget(self.logTitle)

        self.textBrowser = QTextBrowser(self.infoCard)
        self.textBrowser.setMinimumHeight(220)
        self.infoLayout.addWidget(self.textBrowser)

        self.middleLayout.addWidget(self.infoCard, stretch=2)

        self.mainLayout.addLayout(self.middleLayout)

        MainWindow.setCentralWidget(self.centralwidget)

        # Menu & statusbar
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        self.menu = QMenu(self.menubar)
        self.menu.setObjectName(u"menu")
        MainWindow.setMenuBar(self.menubar)

        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.actionOpen_camera = QAction(MainWindow)
        self.actionOpen_camera.setObjectName(u"actionOpen_camera")
        self.menu.addAction(self.actionOpen_camera)
        self.menubar.addAction(self.menu.menuAction())

        self.retranslateUi(MainWindow)
        QMetaObject.connectSlotsByName(MainWindow)

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"Driver Monitoring Studio", None))
        self.menu.setTitle(QCoreApplication.translate("MainWindow", u"Open", None))
        self.actionOpen_camera.setText(QCoreApplication.translate("MainWindow", u"turn on the camera", None))
        self.label.setText(QCoreApplication.translate("MainWindow", u"Camera Feed", None))

    def printf(self, mes):
        self.textBrowser.append(mes)
        cursor = self.textBrowser.textCursor()
        cursor.movePosition(QTextCursor.End)
        self.textBrowser.setTextCursor(cursor)
        self.textBrowser.ensureCursorVisible()
