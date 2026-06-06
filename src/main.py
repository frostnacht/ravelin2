import os
import sys
import time
import subprocess
from pathlib import Path

# Versuche, python-dotenv zu laden, um Umgebungsvariablen aus config.env zu lesen
try:
    from dotenv import load_dotenv
except ImportError:
    print("Fehler: python-dotenv ist nicht installiert. Bitte 'pip install python-dotenv' ausführen.")
    sys.exit(1)

def load_config():
    """Lädt die Konfiguration aus der config.env Datei im Hauptverzeichnis."""
    # Bestimme den Pfad zur config.env (eine Ebene über src/)
    env_path = Path(__file__).parent.parent / 'config.env'
    if env_path.exists():
        load_dotenv(dotenv_path=env_path)
    else:
        print(f"Warnung: {env_path} wurde nicht gefunden. Nutze Standardwerte oder Systemumgebungsvariablen.")

def play_video(video_path):
    """
    Spielt ein Video ab. Nutzt 'mpv' als Mediaplayer.
    Auf dem Raspberry Pi sorgt '--fullscreen' für eine Vollbildanzeige.
    """
    print(f"Starte Videowiedergabe: {video_path}")
    try:
        # Wir nutzen subprocess.run, um zu warten, bis das Video fertig ist.
        # --fullscreen: Vollbild
        # --ontop: Stellt sicher, dass es über dem Standbild liegt
        # --no-terminal: Verhindert Textausgabe im Terminal während der Wiedergabe
        subprocess.run(["mpv", "--fullscreen", "--ontop", "--no-terminal", video_path], check=True)
    except FileNotFoundError:
        print("Fehler: 'mpv' Mediaplayer wurde nicht gefunden. Bitte installieren Sie mpv.")
    except subprocess.CalledProcessError as e:
        print(f"Fehler bei der Videowiedergabe: {e}")

def run_production_mode(pir_pin, video_path):
    """Hauptschleife für den Raspberry Pi mit echtem Bewegungsmelder."""
    try:
        from gpiozero import MotionSensor
    except ImportError:
        print("Fehler: gpiozero kann nicht importiert werden. Sind Sie auf einem Raspberry Pi?")
        print("Wechseln Sie in der config.env zu ENVIRONMENT=development für Simulationstests.")
        return

    print(f"Produktionsmodus aktiv. Überwache PIR-Sensor an Pin {pir_pin}...")
    sensor = MotionSensor(pir_pin)

    try:
        while True:
            # Warten auf Bewegung
            sensor.wait_for_motion()
            print("Bewegung erkannt!")
            play_video(video_path)
            
            # Kurze Pause, um Mehrfachauslösungen direkt nacheinander zu vermeiden
            print("Warte auf Beruhigung des Sensors...")
            sensor.wait_for_no_motion()
            time.sleep(2)
            print("Bereit für nächste Bewegung.")
    except KeyboardInterrupt:
        print("\nBeende Produktionsmodus...")

def run_development_mode(video_path):
    """Simulationsmodus für die Entwicklung am PC."""
    print("Entwicklungsmodus aktiv. Simulation des Bewegungsmelders gestartet.")
    print("Drücken Sie ENTER, um eine Bewegung zu simulieren (Strg+C zum Beenden).")
    
    try:
        while True:
            input(">>> [SIMULATION] Drücken Sie ENTER für 'Bewegung erkannt'...")
            print("Bewegung simuliert!")
            play_video(video_path)
            print("Video beendet. Simulation bereit.")
    except KeyboardInterrupt:
        print("\nBeende Simulationsmodus...")

def main():
    # 1. Konfiguration laden
    load_config()
    
    env = os.getenv("ENVIRONMENT", "development").lower()
    pir_pin = int(os.getenv("PIR_PIN", "4"))
    video_path = os.getenv("VIDEO_PATH", "assets/story.mp4")
    idle_image = os.getenv("IDLE_IMAGE_PATH", "assets/idle.jpg")

    print(f"--- Ravelin 2 Museumssystem ---")
    print(f"Umgebung: {env}")
    print(f"Video: {video_path}")
    print(f"Standbild (Idle): {idle_image}")
    print(f"-------------------------------")

    # 2. Modus auswählen
    if env == "production":
        run_production_mode(pir_pin, video_path)
    else:
        run_development_mode(video_path)

if __name__ == "__main__":
    main()
