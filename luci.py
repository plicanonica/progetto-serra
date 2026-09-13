# luci uv gestite con mosfet logic level
import RPi.GPIO as GPIO

class Luci():
    def __init__(self, PIN, PWM_FREQ=1000):
        self.PIN = PIN
        self.PWM_FREQ = PWM_FREQ
        self.pin_pwm = None

    def setup_gpio(self):
        """Configuro i GPIO solo quando necessario, evitando warning se già attivi."""
        try:
            GPIO.setmode(GPIO.BCM)
        except ValueError:
            pass  # Se è già impostata, ignora l'errore

        # Configura i pin ignorando temporaneamente i warning di occupazione passata
        GPIO.setwarnings(False)
        GPIO.setup(self.PIN, GPIO.OUT)
        GPIO.setwarnings(True)  # Ripristina i warning per altri potenziali problemi gravi

        # Inizializzazione o reset del PWM sul pin ENA
        if self.PIN is not None:
            try:
                self.PIN.stop()
            except:
                pass
        self.pin_pwm = GPIO.PWM(self.PIN, self.PWM_FREQ)
        self.pin_pwm.start(0)

    def acceso(self, l):
        self.setup_gpio()
        self.pin_pwm.ChangeDutyCycle(l)

    def spento(self):
        if self.pin_pwm:
            self.pin_pwm.ChangeDutyCycle(0)

    def disconnect(self):
        if self.pin_pwm:
            self.pin_pwm.stop()
        # Nota: cleanup rimuove la configurazione solo dei pin usati da QUESTA istanza
        GPIO.cleanup((self.PIN))

if __name__ == "__main__":
    uv = Luci(19)
    try:
        while True:
            input_utente = int(input("come devono andare le luci:\n-acceso = 1\n-spento = 0\nctrl+c per uscire"))
            match input_utente:
                case 1:
                    print("luce ON")
                    lum = int(input("pf scrivi valore di luminosità compreso tra 0-100"))
                    uv.acceso(lum)
                case 0:
                    print("luce OFF")
                    uv.spento()
                case _:
                    print("non ho capito.")

    except KeyboardInterrupt:
        print("\nInterrotto dall'utente.")

    finally:
        uv.spento()
        uv.disconnect()
        print("GPIO rilasciati.")
