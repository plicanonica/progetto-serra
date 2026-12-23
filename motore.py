"""
motore DC con driver L298N su Raspberry Pi 4
Libreria: RPi.GPIO
Pin: ENA=GPIO13 (PWM), IN1=GPIO17, IN2=GPIO27
"""

import RPi.GPIO as GPIO
import time

class Motore():
    def __init__(self, ENA, IN1, IN2, PWM_FREQ=1000):
        self.ENA = ENA
        self.IN1 = IN1
        self.IN2 = IN2
        self.PWM_FREQ = PWM_FREQ
        self.pin_pwm = None  # Verrà inizializzato nel setup

    def setup_gpio(self):
        """Configuro i GPIO solo quando necessario, evitando warning se già attivi."""
        try:
            GPIO.setmode(GPIO.BCM)
        except ValueError:
            pass # Se è già impostata, ignora l'errore

        # Configuro i pin ignorando temporaneamente i warning di occupazione passata
        GPIO.setwarnings(False)
        GPIO.setup(self.ENA, GPIO.OUT)
        GPIO.setup(self.IN1, GPIO.OUT)
        GPIO.setup(self.IN2, GPIO.OUT)
        GPIO.setwarnings(True) # Ripristina i warning per altri potenziali problemi gravi

        # SE IL PWM ESISTE GIÀ: non lo ricreo, la funzione di setup termina già.
        if self.pin_pwm is not None:
            return

        # SE IL PWM NON ESISTE: lo creo per la prima volta
        try:
            self.pin_pwm = GPIO.PWM(self.ENA, self.PWM_FREQ)
            self.pin_pwm.start(0)
        except RuntimeError:
            # Caso limite: se Flask si è riavviato male e il PWM risulta ancora attivo, lo sovrascrivo in sicurezza
            self.pin_pwm = GPIO.PWM(self.ENA, self.PWM_FREQ)
            self.pin_pwm.start(0)

    def avanti(self, v, t):
        self.setup_gpio() # Assicura che i pin siano pronti prima di muoversi
        GPIO.output(self.IN1, GPIO.HIGH)
        GPIO.output(self.IN2, GPIO.LOW)

        self.pin_pwm.ChangeDutyCycle(v)
        time.sleep(t)
        self.stop() # Spegne il motore automaticamente dopo il tempo stabilito

    def indietro(self, v, t):
        self.setup_gpio() # Assicura che i pin siano pronti
        GPIO.output(self.IN1, GPIO.LOW)
        GPIO.output(self.IN2, GPIO.HIGH)

        self.pin_pwm.ChangeDutyCycle(v)
        time.sleep(t)
        self.stop() # Spegne il motore automaticamente

    def stop(self):
        # Evita crash se viene chiamato stop() prima che il PWM sia configurato
        if self.pin_pwm:
            GPIO.output(self.IN1, GPIO.LOW)
            GPIO.output(self.IN2, GPIO.LOW)
            self.pin_pwm.ChangeDutyCycle(0)

    def disconnetti(self):
        if self.pin_pwm:
            self.pin_pwm.stop()
        # Nota: cleanup rimuove la configurazione solo dei pin usati da QUESTA istanza
        GPIO.cleanup((self.ENA, self.IN1, self.IN2))

if __name__ == "__main__":
    pompa = Motore(13,5,6)
    try:
        while True:
            input_utente = input("come deve andare il motore:\n-fw\n-bw\n-st\nctrl+c per uscire")
            match input_utente:
                case "fw":
                    print("Test motore DC - direzione avanti")
                    dati = input("pf scrivi vel,durata").split(",")
                    vel = int(dati[0].strip())
                    durata = int(dati[1].strip())

                    pompa.avanti(vel,durata)
                    pompa.stop()
                case "bw":
                    print("Test motore DC - direzione avanti")
                    dati = input("pf scrivi vel,durata").split(",")
                    vel = int(dati[0].strip())
                    durata = int(dati[1].strip())

                    pompa.indietro(vel, durata)
                    pompa.stop()
                case "st":
                    pompa.stop()
                case _:
                    print("non ho capito.")

    except KeyboardInterrupt:
        print("\nInterrotto dall'utente.")

    finally:
        pompa.stop()
        pompa.disconnetti()
        print("GPIO rilasciati correttamente.")
