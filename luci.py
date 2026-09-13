# luci uv gestite con mosfet logic level
import RPi.GPIO as GPIO

class Luci():
    def __init__(self, PIN, PWM_FREQ=1000):
        self.PIN = PIN
        self.PWM_FREQ = PWM_FREQ
        self.pin_pwm = None # Conterrà l'istanza del PWM

    def setup_gpio(self):
        """Configuro i GPIO solo quando necessario, gestendo correttamente il PWM se già attivo."""
        try:
            GPIO.setmode(GPIO.BCM)
        except ValueError:
            pass  # Se è già impostata la modalità, ignora l'errore

        # Configura i pin ignorando temporaneamente i warning di occupazione passata
        GPIO.setwarnings(False)
        GPIO.setup(self.PIN, GPIO.OUT)
        GPIO.setwarnings(True)

        # SE IL PWM ESISTE GIÀ: non lo ricreo, la funzione di setup termina già.
        if self.pin_pwm is not None:
            return

        # SE IL PWM NON ESISTE: lo creo per la prima volta
        try:
            self.pin_pwm = GPIO.PWM(self.PIN, self.PWM_FREQ)
            self.pin_pwm.start(0)
        except RuntimeError:
            # Caso limite: se Flask si è riavviato male e il PWM risulta ancora attivo, lo sovrascrivo in sicurezza
            self.pin_pwm = GPIO.PWM(self.PIN, self.PWM_FREQ)
            self.pin_pwm.start(0)

    def acceso(self, l):
        self.setup_gpio()
        self.pin_pwm.ChangeDutyCycle(l)

    def spento(self):
        # Usiamo setup_gpio() anche qui per sicurezza, se il server viene avviato con luci spente
        self.setup_gpio()
        if self.pin_pwm:
            self.pin_pwm.ChangeDutyCycle(0)

    def disconnect(self):
        if self.pin_pwm:
            try:
                self.pin_pwm.stop()
            except:
                pass
        # Nota: per passare un singolo pin a cleanup, serve una tupla con la virgola finale (self.PIN,)
        GPIO.cleanup((self.PIN,))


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
