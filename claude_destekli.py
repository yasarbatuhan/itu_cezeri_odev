import sys
import json
import paho.mqtt.client as mqtt
from PyQt6.QtCore import QObject, QThread, pyqtSignal
from PyQt6.QtWidgets import QApplication, QPushButton, QVBoxLayout, QWidget


class MqttIsci(QObject):
    def baglan(self):
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self.client.connect("test.mosquitto.org", 1883, 60)
        self.client.loop_start()

    def komut_gonder(self, komut):
        mesaj = json.dumps({"komut": komut})
        self.client.publish("cezeri/yasarbatuhan/komut", mesaj)


class Pencere(QWidget):
    komut_istegi = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        duzen = QVBoxLayout()
        for ad in ["ARM", "TAKEOFF", "MOVE", "LAND", "DISARM"]:
            buton = QPushButton(ad)
            buton.clicked.connect(lambda control, a=ad: self.komut_istegi.emit(a))
            duzen.addWidget(buton)
        self.setLayout(duzen)

        self.thread = QThread()
        self.isci = MqttIsci()
        self.isci.moveToThread(self.thread)
        self.thread.started.connect(self.isci.baglan)
        self.komut_istegi.connect(self.isci.komut_gonder)
        self.thread.start()


app = QApplication(sys.argv)
pencere = Pencere()
pencere.show()
sys.exit(app.exec())