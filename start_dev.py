import subprocess
import time
import os
import sys

# DEIN BEFEHL (angepasst für Netzwerk-Zugriff)
COMMAND = "npm run dev -- --host"

def kill_process_tree(pid):
    """Beendet den Prozess und alle Unterprozesse (Node, Vite)"""
    try:
        # Windows-Befehl zum harten Beenden des Prozessbaums
        subprocess.call(['taskkill', '/F', '/T', '/PID', str(pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass

def main():
    print("========================================")
    print("🚀 VORRATSMEISTER MANAGER")
    print("   Befehl: 'r' + Enter für NEUSTART")
    print("   Befehl: 'q' + Enter für ENDE")
    print("========================================")

    current_process = None

    while True:
        # 1. Server starten
        if current_process is None:
            print(f"\n[Manager] Starte Server ({COMMAND})...\n")
            # shell=True ist wichtig für Windows
            current_process = subprocess.Popen(COMMAND, shell=True)

        # 2. Auf Eingabe warten
        try:
            user_input = input() # Wartet auf deine Eingabe
        except EOFError:
            break

        # 3. Befehle auswerten
        command = user_input.strip().lower()

        if command == 'r':
            print("\n[Manager] 🔄 Starte neu...")
            if current_process:
                kill_process_tree(current_process.pid)
                current_process = None # Schleife startet ihn oben neu
            time.sleep(1) # Kurze Pause zum Port freigeben

        elif command == 'q':
            print("\n[Manager] 👋 Beende alles.")
            if current_process:
                kill_process_tree(current_process.pid)
            sys.exit(0)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        # Falls du doch Strg+C drückst
        print("\n[Manager] Beende...")