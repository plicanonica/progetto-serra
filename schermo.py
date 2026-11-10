#tutte librerie che riguardano il rpi4 (eccetto PIL)
import board
import busio
from adafruit_ssd1306 import SSD1306_I2C
from PIL import Image, ImageDraw, ImageFont

import subprocess
#indirizzo_ip = subprocess.check_output(["hostname", "-I"]).decode().split()[0]

class Oled:
    """Classe che gestisce schermo OLED SSD1306."""
    def __init__(self, width=128,height=64,addr=0x3C):
        #salvataggio delle dimensioni (default, o in input) passate al costruttore come variabili/proprietà fisse della classe OLED.
        self.width = width
        self.height = height
        #salvo anche l'indirizzo I2C:
        self.addr = addr
        # Inizializzazione I2C e display oled:
        self.i2c = busio.I2C(board.SCL, board.SDA)
        self.oled = SSD1306_I2C(self.width, self.height, self.i2c, addr=self.addr)
        #CREO buffer di immagine per PIL
        self.image = Image.new("1", (self.width, self.height))
        self.draw = ImageDraw.Draw(self.image)
        # Caricamento dei font
        font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" # variabile locale volatile
        self.font_grande = ImageFont.truetype(font_path, 16)
        self.font_piccolo = ImageFont.truetype(font_path, 12)

    def pulisci(self):
        self.oled.fill(0)
        self.oled.show()
        #creo rettangolo nero che copre lo schermo.
        self.draw.rectangle((0, 0, self.width, self.height), outline=0, fill=0)
    def mostra(self,temperatura,umidita):
        #pulizia del buffer prima di scrivere
        self.draw.rectangle((0, 0, self.width, self.height), outline=0, fill=0)
        #intestazione
        self.draw.text((0,0),f"IP: non disponibile", font=self.font_piccolo, fill=255)
        #scrittura dei dati rivevati da sensore DHT11 (che verranno passati al metodo mostra() come parametri di temperatura e umidita)
        if temperatura is not None and umidita is not None:
            self.draw.text((0, 20), f"Temp: {temperatura}°C", font=self.font_grande, fill=255)
            self.draw.text((0, 42), f"Hum: {umidita}%", font=self.font_grande, fill=255)
        else:
            self.draw.text((0, 25), "Errore lettura", font=self.font_piccolo, fill=255)

        # Invia l'immagine allo schermo
        self.oled.image(self.image)
        self.oled.show()
