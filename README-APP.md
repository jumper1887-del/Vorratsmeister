# VorratsMeister – Web-App (ohne Flutter)

Diese Version der App ist eine **reine Web-App** (React + Vite + TypeScript). Du kannst sie im Browser bearbeiten und lokal entwickeln. Später lässt sich daraus eine APK bauen (z.B. mit Capacitor).

## Voraussetzungen

- **Node.js** (z.B. 18 oder 20) – [nodejs.org](https://nodejs.org)

## Lokale Installation

```bash
cd Vorratsmeister
npm install
```

Alle Pakete werden lokal in `node_modules` installiert.

## Entwicklung (im Web bearbeiten)

```bash
npm run dev
```

Dann im Browser öffnen: **http://localhost:1887**

- Änderungen am Code werden automatisch neu geladen (Hot Reload).
- Daten werden im **localStorage** des Browsers gespeichert (Schlüssel: `vm_rooms`, `vm_furniture`, `vm_items`).

## Produktions-Build

```bash
npm run build
```

Ergebnis liegt in **`dist/`**. Zum lokalen Testen:

```bash
npm run preview
```

Öffne http://localhost:1887 und prüfe die gebaute Version.

## Später: APK bauen (ohne Flutter)

Um aus der Web-App eine **Android-APK** zu erstellen, kannst du z.B. **Capacitor** verwenden:

1. **Build der Web-App** (wie oben):
   ```bash
   npm run build
   ```

2. **Capacitor einrichten** (einmalig):
   ```bash
   npm install @capacitor/core @capacitor/cli @capacitor/android
   npx cap init VorratsMeister com.vorratsmeister.app
   npx cap add android
   ```

3. **Web-Build in das Android-Projekt kopieren**:
   ```bash
   npx cap copy
   ```

4. **APK bauen** (Android Studio oder CLI):
   - Android Studio öffnen: `npx cap open android`
   - Oder mit Gradle: im Ordner `android/` den üblichen Build ausführen.

Die App läuft dann als native Hülle um deine Web-App; Kamera/Benachrichtigungen müssten bei Bedarf über Capacitor-Plugins nachgerüstet werden.

**Alternative:** PWA (Progressive Web App) mit **Bubblewrap** (TWA) – die Web-App als „Add to Home Screen“ nutzen oder als Trusted Web Activity verpacken.

## Kurzüberblick

- **Bearbeiten:** Code in `src/` anpassen, mit `npm run dev` testen.
- **Daten:** localStorage (Web); keine SQLite im Browser.
- **API:** OpenFoodFacts für EAN-Suche (Name, Marke, Bild).
- **Kein Flutter:** Nur Web-Stack (React, Vite, TypeScript).

Details zum gewünschten Verhalten stehen in **README.md** und **README-2.md**.
