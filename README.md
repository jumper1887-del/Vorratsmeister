# VorratsMeister – Dokumentation Teil 1

Diese Dokumentation beschreibt, was die App VorratsMeister tut, welche Schritte ablaufen, wie das Layout aufgebaut ist, welche Pakete verwendet werden, was auf Android eingerichtet wurde und wie die API-Anbindung funktioniert. Es geht um das Verhalten und die Abläufe, nicht um die Zuordnung zu einzelnen Programmdateien der App.

**Bei den Dateien:**  
Die Dokumentation besteht aus zwei Dateien: **README.md** (Teil 1 – Überblick, Pakete, Android, API, Layout, Abläufe, Schema, Web, Build) und **README-2.md** (Teil 2 – jeden Schritt im Detail, Datenfluss, Benachrichtigungen, Web-Persistenz, Sonderfälle). Welche Programmdateien der App welche Aufgabe haben, wird in dieser Doku nicht beschrieben.

---

## Was die App macht – Kurzüberblick

VorratsMeister ist eine App zur Verwaltung von Haushaltsvorräten. Der Nutzer kann Lagerräume anlegen (z. B. Küche, Keller), in jedem Raum Möbelstücke mit Fächern definieren (z. B. Kühlschrank mit mehreren Fächern, Regal mit Schubladen) und Produkte diesen Orten zuordnen. Jedes Produkt hat einen Namen, eine Menge, eine Einheit, ein Erstellungs- und ein Verfallsdatum. Produkte können manuell eingegeben oder per Barcode (EAN) gescannt werden; bei einem Scan wird die OpenFoodFacts-API aufgerufen, um Namen, Marke und Bild zu laden. Zwei Tage vor Ablauf des Verfallsdatums kann eine lokale Benachrichtigung erscheinen. Die App läuft auf Android, im Browser (Web) und kann für weitere Plattformen gebaut werden. Auf dem Handy gibt es zwei Hauptbereiche: Inventar (Räume, Möbel, Produkte) und einen eingebetteten Browser (Google). Einstellungen und Lagerortverwaltung sind über das Zahnrad in der Inventar-Ansicht erreichbar.

---

## Installierte Pakete und deren Rolle

Alle Abhängigkeiten stehen in der Projektkonfiguration mit konkreten Versionen.

**sqflite**  
Ermöglicht eine lokale SQLite-Datenbank auf dem Gerät. Beim ersten Start wird eine Datenbankdatei angelegt mit Tabellen für Räume, Möbel und Produkte. Jedes Einfügen, Aktualisieren oder Löschen von Räumen, Möbeln oder Produkten geht über diese Datenbank. Ohne dieses Paket gäbe es keine dauerhafte Speicherung auf dem Handy.

**path**  
Wird genutzt, um den Pfad zur Datenbankdatei zu bauen (Verzeichnis der App-Daten + Dateiname). So findet die App die SQLite-Datei unabhängig vom Gerät.

**mobile_scanner**  
Stellt die Barcode-Scanner-Funktion bereit. Wenn der Nutzer „Kamera-Scanner starten“ wählt, wird die Kamera geöffnet und kontinuierlich nach Barcodes gesucht. Sobald ein Code erkannt wird, wird er ausgelesen (typisch EAN-13) und an den Rest der App übergeben. Ohne dieses Paket gäbe es nur die manuelle EAN-Eingabe.

**http**  
Wird für den Aufruf der OpenFoodFacts-API verwendet. Sobald eine EAN-Nummer vorliegt (Scan oder manuell), wird eine GET-Anfrage an die API gesendet. Die Antwort wird geparst; bei Erfolg werden Produktname, Marke und Bild-URL übernommen und im Hinzufügen-Fenster angezeigt. Ohne dieses Paket würden nach Scan/Eingabe nur leere Felder erscheinen.

**Lokale Benachrichtigungen (Paket)**  
Verwaltet lokale Benachrichtigungen auf dem Gerät. Beim Speichern eines Produkts mit Verfallsdatum kann eine Benachrichtigung geplant werden (z. B. zwei Tage vor Ablauf, morgens um 10 Uhr). Beim Löschen des Produkts wird die zugehörige Benachrichtigung abgesagt. Auf der Web-Plattform wird dieser Dienst nicht genutzt.

**intl**  
Wird für die Formatierung von Datum und Zeit genutzt (z. B. „dd.MM.yy“ für die Anzeige von Erstellungs- und Verfallsdatum in Fenstern und Listen). So erscheinen Daten einheitlich lesbar.

**permission_handler**  
Wird beim Start der App (nur nicht auf Web) genutzt, um die Berechtigungen für Kamera und Benachrichtigungen anzufordern. Ohne Kamera-Berechtigung funktioniert der Barcode-Scanner nicht; ohne Benachrichtigungsberechtigung können die Verfalls-Erinnerungen unter Android 13+ nicht angezeigt werden.

**timezone**  
Wird vom Benachrichtigungsdienst genutzt, um die geplante Benachrichtigung in der lokalen Zeitzone zu terminieren (z. B. „zwei Tage vor Ablauf, 10:00 Uhr“). So erscheint die Erinnerung zur richtigen Zeit.

**shared_preferences**  
Einfacher Schlüssel-Wert-Speicher. Auf der Web-Plattform werden damit Räume, Möbel und Produkte persistiert, weil dort keine SQLite-Datenbank zur Verfügung steht. Die Daten werden als JSON-Strings gespeichert und beim nächsten Besuch wieder geladen. Auf dem Handy wird SharedPreferences für diese Zwecke nicht genutzt; dort dient SQLite der Persistenz.

**WebView (Paket)**  
Ermöglicht den eingebetteten Browser-Tab in der App. Dort wird eine WebView mit fester Start-URL (Google) angezeigt. Der Nutzer kann in dieser Ansicht surfen, ohne die App zu verlassen. Ladezustand und Reload-Button werden von der App gesteuert.

Die App hat eine einheitliche Oberfläche mit Teal-Farben und klarer Navigation.

---

## Android – was bereits eingerichtet ist

Die Android-Variante der App ist so konfiguriert, dass Kamera, Internet und Benachrichtigungen funktionieren.

**Kamera**  
Es ist eine Berechtigung für die Kamera eingetragen, und es ist vermerkt, dass die Kamera optional ist (damit die App auch auf Geräten ohne Kamera installierbar bleibt). Der Barcode-Scanner nutzt diese Berechtigung, sobald der Nutzer den Scanner öffnet.

**Internet**  
Die Internet-Berechtigung ist gesetzt. Sie wird für den OpenFoodFacts-API-Aufruf (Produktdaten nach EAN) und für die WebView (Google/Browser-Tab) benötigt.

**Benachrichtigungen**  
Die Berechtigung für Benachrichtigungen (POST_NOTIFICATIONS) ist eingetragen. Unter Android 13 und höher muss der Nutzer diese Berechtigung erlauben, damit die Verfalls-Erinnerungen angezeigt werden können. Beim Start wird sie angefragt.

**App-Name und Icon**  
Die App erscheint unter dem Namen „vorrats_meister“ (Label) und nutzt das Standard-Launcher-Icon. Die Hauptaktivität ist als Launcher konfiguriert.

Es sind keine weiteren speziellen Konfigurationen (z. B. für Hintergrunddienste oder spezielle Intents) nötig; die App arbeitet mit diesen Einstellungen für Scanner, API und Benachrichtigungen.

**Für Android installierte Pakete (Auswahl):**  
- **sqflite** – lokale SQLite-Datenbank (Räume, Möbel, Produkte)  
- **path** – Pfad zur Datenbankdatei  
- **mobile_scanner** – Barcode-/Kamera-Scanner für EAN  
- **http** – OpenFoodFacts-API (Produktdaten)  
- **Lokale Benachrichtigungen** (Paket für Verfalls-Erinnerungen)  
- **intl** – Datumsformat (z. B. dd.MM.yy)  
- **permission_handler** – Abfrage Kamera und Benachrichtigungen  
- **timezone** – Zeit für geplante Benachrichtigungen  
- **shared_preferences** – wird auf Web für Speicher genutzt; auf Android optional  
- **WebView-Paket** – eingebetteter Browser-Tab (Google)  

Alle genannten Pakete werden über die Projektkonfiguration (pubspec) mit festen Versionen eingebunden. Es wird kein Verweis auf ein bestimmtes Framework verwendet; die Liste beschreibt nur, welche Funktionsbereiche auf Android durch installierte Pakete abgedeckt sind.

---

## API – OpenFoodFacts, was passiert dabei

Die App verwendet ausschließlich die **OpenFoodFacts-API** (world.openfoodfacts.net), um aus einer EAN-Nummer Produktdaten zu holen.

**Wann wird die API aufgerufen?**  
Sobald eine EAN-Nummer vorliegt: entweder weil der Nutzer einen Barcode gescannt hat oder weil er sie im Fenster „EAN Nummer eingeben“ eingegeben und „Produktsuche“ gewählt hat. Es wird keine andere API für Produktdaten genutzt.

**Ablauf im Detail:**  
Es wird eine GET-Anfrage an die URL  
`https://world.openfoodfacts.net/api/v2/product/<EAN>`  
gesendet. Die Antwort ist JSON. Darin wird geprüft, ob `status == 1` ist. Wenn ja, gilt das Produkt als gefunden. Aus dem Objekt `product` werden gelesen:  
- `product_name` → wird als Produktname im Hinzufügen-Fenster gesetzt  
- `brands` → wird als Marke übernommen  
- `image_front_url` → URL eines Produktbildes; wenn vorhanden, wird es im Fenster angezeigt und die URL wird mit dem Produkt gespeichert  

Wenn die API nicht erreichbar ist, einen Fehler liefert oder `status != 1` (Produkt unbekannt), wird trotzdem das Hinzufügen-Fenster geöffnet, aber mit leeren Feldern bzw. nur der eingegebenen EAN; der Nutzer kann alles manuell ausfüllen. Es gibt keine weitere API für Barcode-Lookups (z. B. keine andere Datenbank).

**Speicherung:**  
EAN (oder „manuell“), Name, Marke, Bild-URL, Menge, Einheit, Erstellungs- und Verfallsdatum sowie der Lagerort (Raum > Möbel > ggf. Fach) werden lokal in der App gespeichert. Es wird nichts dauerhaft an OpenFoodFacts zurückgemeldet; die Nutzung ist rein lesend.

---

## Aufbau des Layouts – von oben nach unten

Die App hat durchgängig ein Teal-Farbschema und eine zentrale Kopfleiste.

**Start nach dem Öffnen**  
Oben steht die Titelleiste („VorratsMeister“ im Inventar-Tab, „Google Suche“ im Browser-Tab). Darunter der Inhalt, darunter die untere Navigation mit „Inventar“ und „Google“. Beim Wechsel zwischen den Tabs bleibt der jeweilige Zustand erhalten (beide Bereiche bleiben „aktiv“).

**Inventar – leerer Zustand**  
Wenn noch keine Räume existieren, wird in der Mitte eine große weiße Karte mit abgerundeten Ecken angezeigt. Darauf: ein rundes Icon (Warenkorb mit Plus), darunter der Text „Produkt hinzufügen“ und „Hier klicken“. Die Karte hat einen leichten Schatten und einen dezenten Teal-Rahmen. Darunter steht ein Text-Button „Lagerraum verwalten“ mit Icon. Ein Tipp auf die Karte oder auf den Button öffnet entweder die Optionen zum Hinzufügen (manuell oder EAN/Scanner) oder die Lagerortverwaltung. Wenn noch keine Räume da sind, erscheint zuerst ein Hinweis „Bitte erstelle erst einen Raum“ mit der Möglichkeit, in die Lagerortverwaltung zu springen.

**Inventar – mit Räumen**  
Sobald mindestens ein Raum angelegt ist, wird statt der großen Karte ein Grid angezeigt. Das Grid hat sechs Spalten; die Zellen haben ein festes Seitenverhältnis, damit die Karten nicht zu hoch werden. Jede Zelle ist eine weiße Karte mit Schatten und Teal-Rand. In der Mitte der Karte: ein farbiges Icon (je nach Raumnamen abgeleitet, z. B. Küche, Schlafzimmer, Keller) in einem kleinen Quadrat mit Verlauf und Schatten; darunter der Raumname in kleiner, fett gesetzter Schrift. Oben rechts auf der Karte sitzt ein kleines Stift-Icon zum Bearbeiten des Raums. Ein Tipp auf die Karte öffnet die Ansicht dieses Raums (Möbelliste); ein Tipp auf das Stift-Icon öffnet den Fenster zum Umbenennen oder Löschen des Raums.

**Raumansicht**  
Oben die Titelleiste mit dem Raumnamen. Wenn der Raum noch keine Möbel hat, erscheint in der Mitte ein Hinweis „Keine Möbel in diesem Raum“ und ein Tipp zum Anlegen. Sind Möbel vorhanden, wird wieder ein sechsspaltiges Grid mit weißen Karten angezeigt. Jede Karte zeigt ein Icon (abhängig vom Möbeltyp: Regal, Kühlschrank, Schrank, Kiste, Gefrierfach), den Möbelnamen und die Anzahl der Fächer (z. B. „3 Fächer“). Ein Tipp öffnet die Möbel-Detailansicht (Produkte nach Fächern). Unten schwebt ein erweiterter Floating-Button „In [Raumname] hinzufügen“, mit dem direkt ein Produkt in diesem Raum angelegt werden kann.

**Möbel-Detailansicht**  
Titelleiste mit Möbelname und darunter dem Raumnamen. Der Inhalt ist eine vertikale Liste: Für jedes Fach (1 bis N) wird ein Abschnitt angezeigt. Jeder Abschnitt hat eine kleine Teal-Überschrift „Fach 1“, „Fach 2“ usw. (oder die gewählte Bezeichnung, z. B. „Schublade 1“). Darunter liegen die Produktkarten in einem weiteren sechsspaltigen Grid. Jede Produktkarte zeigt: oben ein Bild (wenn von der API vorhanden) oder ein Platzhalter mit Icon und Namen; darunter den Produktnamen, Menge mit Einheit und das Verfallsdatum. Abgelaufene Produkte haben das Datum in Rot, sonst in Teal. Wenn ein Fach leer ist, wird „Leeres Fach“ in Grau angezeigt.

**Eingabefenster**  
Alle Eingabefenster sind zentriert mit Titel, Inhalt und Buttons (Abbrechen, Speichern/Löschen/Hinzufügen). Beim Hinzufügen von Produkten: Textfelder für Name, Menge, Einheit (Dropdown), Erstellungs- und Verfallsdatum (tappable, öffnen Datumswähler), Raum-Dropdown, Möbel-Dropdown, bei mehreren Fächern ein Fach-Dropdown. Optional wird ein Bild von der API angezeigt. Beim Anlegen von Räumen gibt es Vorschlags-Chips (Wohnzimmer, Küche, Keller usw.), die den Namen ins Textfeld setzen. Beim Anlegen von Möbeln: Name, Anzahl Unterteilungen, Typ (Regal, Kühlschrank, Schrank, Kiste, Gefrierfach) als Icon-Auswahl, und eine Bezeichnung für die Unterteilung (Fach, Schublade, Auszug usw.).

**Browser-Tab**  
Vollflächige WebView mit Google als Start-URL. Oben die Titelleiste „Google Suche“ und Reload-Button. Während die Seite lädt, wird ein Ladeindikator in der Mitte angezeigt.

**Einstellungen**  
Liste mit Einträgen: „Lagerorte verwalten“ (führt zur Lagerortverwaltung), Trennlinie, „Über die App“ mit Versionsangabe (z. B. 0.01). Tipp auf „Über die App“ öffnet den systemüblichen About-Hinweis.

**Lagerortverwaltung**  
Oben „Lagerorte“. Darunter ein großer Button „Neuen Raum hinzufügen“. Dann eine Liste aller Räume; der ausgewählte Raum ist mit Teal-Hintergrund hervorgehoben. Jeder Eintrag zeigt Icon, Namen, Bearbeiten-Button und Pfeil. Tipp auf einen Raum lädt die zugehörigen Möbel. Unter einer Trennlinie steht „Möbelstücke in Auswahl:“ und darunter die Liste der Möbel des gewählten Raums mit Namen und Fächeranzahl; jedes Möbel kann bearbeitet oder gelöscht werden. Wenn ein Raum gewählt ist, erscheint ein Floating-Button „Möbel dazu“, um ein neues Möbel mit Typ und Fach-Bezeichnung anzulegen.

**Farben und Icons**  
Räume bekommen automatisch ein Icon und eine Farbe anhand des Namens (z. B. Küche → Orange, Schlafzimmer → Blau, Keller → Grau). Möbel-Icons hängen vom Typ ab (Regal, Kühlschrank, Schrank, Kiste, Gefrierfach). Die Logo-Kästchen sind kleine Quadrate mit Verlauf und Schatten in der jeweiligen Farbe und einem weißen Icon. So ist das Layout durchgängig: Kopfleiste teal, Buttons und Akzente teal, Karten weiß mit dezentem Schatten, Texte dunkel mit Ausnahme von Hinweisen in Grau.

---

## Ablauf beim Start der App

Beim Öffnen der App wird der Benachrichtigungsdienst gestartet (auf Web entfällt das). Die Zeitzonen werden geladen (für Verfalls-Erinnerungen). Auf Web werden Räume, Möbel und Produkte aus dem lokalen Speicher geladen. Auf dem Handy werden Kamera- und Benachrichtigungsberechtigung angefragt. Danach erscheint die Hauptansicht mit zwei Tabs (Inventar und Google). Die Inventar-Ansicht lädt Räume und Produkte und zeigt entweder das leere Bild oder das Raum-Raster.

---

## Ablauf beim Hinzufügen eines Produkts (mit EAN)

Der Nutzer tippt auf den schwebenden Plus-Button. Es erscheint ein Fenster mit zwei Optionen: „Manuell hinzufügen“ und „Mit EAN Nummer hinzufügen“. Wählt er die EAN-Option, öffnet sich ein weiteres Fenster: Textfeld für die EAN-Nummer, Button „Kamera-Scanner starten“ und Button „Produktsuche“. Wenn er eine Nummer eintippt und „Produktsuche“ wählt (oder nach einem Scan), wird die OpenFoodFacts-API mit dieser Nummer aufgerufen. Die Antwort wird ausgewertet; bei Erfolg werden Name, Marke und Bild-URL übernommen. Dann erscheint das große „Produkt hinzufügen“-Fenster mit vorausgefülltem Namen, optional Bild, Erstellungsdatum (heute), Verfallsdatum (z. B. in 30 Tagen), Menge 1, Einheit „Stück“, und Dropdowns für Raum, Möbel und ggf. Fach. Der Nutzer kann alles anpassen und auf „Speichern“ tippen. Das Produkt wird in der Datenbank bzw. im Web-Speicher eingetragen, eine Verfalls-Benachrichtigung wird geplant (zwei Tage vor Ablauf, 10 Uhr), und die Ansicht wird aktualisiert. Wenn beim API-Aufruf ein Fehler auftritt oder das Produkt nicht gefunden wird, wird dasselbe Fenster mit leeren Feldern geöffnet; die EAN bleibt als Barcode gespeichert, der Rest wird manuell ausgefüllt.

---

## Kurz: Web und Build

Für das Web wird ein separates Build erzeugt. Die Startseite im Browser kann die volle App sein oder eine einfache HTML-Übersicht (Räume/Möbel/Produkte aus demselben lokalen Speicher). Der lokale Speicher nutzt dieselben Schlüssel, damit Daten zwischen Übersicht und App geteilt werden können. Zum lokalen Testen wird ein Webserver auf Port 1887 gestartet (per Skript; falls weder Node noch Python verfügbar sind, wird ein eingebauter PowerShell-Webserver verwendet). Details zu jedem Schritt, Datenfluss, Benachrichtigungen und Web-Logik stehen in der zweiten Dokumentation (README-2.md).

---

## Installation und Build – Ablauf

Damit die App lauffähig ist, werden die Abhängigkeiten geladen. Danach kann die App auf Android oder im Browser gestartet werden. Für das Web wird eine Browser-Ausgabe erzeugt; Skripte starten einen lokalen Server (oder einen eingebauten, wenn weder Node noch Python da sind). Zum Testen reicht es, die Skripte auszuführen und die angezeigte URL im Browser zu öffnen.

---

## Datenbank-Schema (Mobile) – Tabellen und Felder

Die SQLite-Datenbank auf dem Handy enthält genau drei Tabellen. Die Tabelle für Räume speichert nur die ID (autoincrement) und den Namen. Die Tabelle für Möbel speichert ID, Namen, die Raum-ID (Fremdschlüssel), die Anzahl der Fächer, den Typ (z. B. Shelf, Refrigerator) und die Bezeichnung der Unterteilung (z. B. Fach, Schublade). Die Tabelle für Produkte speichert ID, Barcode (EAN oder „manuell“), Name, Marke, Menge (als Zahl), Einheit (Text), Erstellungsdatum und Verfallsdatum (als ISO-8601-Strings), den Lagerort als einen einzigen Text (z. B. „Küche > Kühlschrank (Fach 2)“) und optional eine Bild-URL. Es gibt keine weitere Tabelle für Kategorien oder Einkaufslisten; die gesamte Logik baut auf diesen drei Tabellen und dem location-String auf. Beim Anlegen der Datenbank wird außerdem die Option für Fremdschlüssel aktiviert, damit referentielle Integrität möglich ist (z. B. beim Löschen von Räumen, je nach Konfiguration).

---

## Einheiten und Mengen

Produkte haben eine Menge (Zahl) und eine Einheit. Die Einheit wird aus einer festen Liste ausgewählt: Stück, kg, g, L, ml, Packung. Diese Liste erscheint in allen Fenstern zum Hinzufügen oder Bearbeiten von Produkten als Dropdown. Die Menge wird als Dezimalzahl gespeichert; die Anzeige zeigt z. B. „2.5 kg“ oder „1 Stück“. Eine Umrechnung zwischen Einheiten oder eine Prüfung auf Plausibilität (z. B. dass „kg“ und „g“ zusammenpassen) gibt es nicht – die App speichert nur die eingegebenen Werte und zeigt sie in der Möbel-Detailansicht an.

---

## Verfallsdatum und Erstellungsdatum

Jedes Produkt hat ein Erstellungsdatum und ein Verfallsdatum. Beide werden im ISO-8601-Format gespeichert und in der Oberfläche im Format „dd.MM.yy“ angezeigt. Beim Anlegen eines Produkts wird standardmäßig „heute“ als Erstellungsdatum und „heute + 30 Tage“ als Verfallsdatum vorgeschlagen; der Nutzer kann beide über Datumswähler ändern. Das Verfallsdatum wird genutzt, um die Produktliste nach Ablauf zu sortieren (früheste zuerst) und um in der Möbel-Detailansicht abgelaufene Produkte mit roter Datumsanzeige zu kennzeichnen. Zwei Tage vor dem Verfallsdatum wird, sofern die App nicht im Web läuft, eine lokale Benachrichtigung geplant. Es gibt keine automatische Löschung oder Archivierung abgelaufener Produkte; der Nutzer muss sie bei Bedarf selbst entfernen.

---

## Lagerort-String: wie Raum, Möbel und Fach abgebildet werden

Der Lagerort eines Produkts wird nicht als mehrere Fremdschlüssel gespeichert, sondern als ein einziger Text. Das Format ist: „Raumname > Möbelname“ oder „Raumname > Möbelname (Fachbezeichnung Fachnummer)“, z. B. „Küche > Kühlschrank (Fach 2)“. Beim Filtern von Produkten für einen Raum wird geprüft, ob der location-String mit dem Raumnamen beginnt. Beim Filtern für ein Möbel wird geprüft, ob der location-String mit „Raumname > Möbelname“ beginnt. Die Zuordnung zu einem Fach erfolgt über ein Muster im String: „(Fach 1)“ oder „(Schublade 2)“ usw. So bleibt die Datenbank einfach (eine Produkt-Tabelle), und die App kann trotzdem nach Raum, Möbel und Fach gruppieren und anzeigen. Wenn ein Raum oder ein Möbel umbenannt wird, werden bestehende Produkte nicht automatisch aktualisiert – ihr location-String bleibt alt. Daher sollte Umbenennen mit Bedacht genutzt werden, oder es müsste in einer zukünftigen Version eine Aktualisierung aller betroffenen Produkte erfolgen.

---

## Theme und Farben im Detail

Die App verwendet ein einheitliches Farbschema auf Basis von Teal. Die Kopfleiste ist teal, Titel und Icons darin weiß. Buttons und hervorgehobene Elemente (z. B. ausgewählter Tab, schwebende Buttons) sind teal. Die Karten im Raster sind weiß mit dezentem Schatten und Teal-Rand. Die Icon-Kästchen für Räume und Möbel haben einen Verlauf (z. B. Orange für Küche, Blau für Wohn/Schlaf) und ein weißes Symbol. Texte sind dunkel; Hinweise in Grau. Abgelaufene Verfallsdaten in Rot, sonst in hellem Teal. Buttons, Fenster und Listen wirken einheitlich.

---

## Scanner: Ablauf von der Kamera bis zur API

Wenn der Nutzer den Kamera-Scanner startet, wird eine neue Vollbild-Ansicht geöffnet. Die Kamera wird gestartet und analysiert fortlaufend die Bilder und sucht nach Barcode-Mustern. Sobald ein Barcode erkannt und dekodiert wird (typisch EAN-13 im Lebensmittelbereich), wird die Rohzeichenkette (die Ziffernfolge) an den Aufrufer übergeben. Die Scanner-Ansicht wird sofort geschlossen, und der Aufrufer erhält die EAN. Mit dieser EAN wird als Nächstes die OpenFoodFacts-API aufgerufen; die Antwort wird verarbeitet und das Produkt-Eingabefenster mit den gefundenen Daten (oder leeren Feldern bei Fehler) geöffnet. Der Nutzer sieht also: Scan → kurzes Schließen des Scanners → Produkt-Fenster. Es gibt keine separate „Scan-Ergebnis“-Seite; der Scan führt direkt in den Hinzufügen-Fenster.

---

## Web vs. Handy: was gleich ist und was anders ist

Gleich ist die Oberfläche: Dieselben Bildschirme, dieselben Fenster, dieselbe Navigation und das gleiche Layout. Gleich ist auch die Logik für Räume, Möbel und Produkte (Anzeige, Filterung, Lagerort-String). Unterschiede: Auf dem Handy wird eine SQLite-Datenbank verwendet; im Web werden die Daten in Listen im Speicher gehalten und in den lokalen Speicher (localStorage-ähnlich) geschrieben. Auf dem Handy werden Kamera- und Benachrichtigungsberechtigungen angefragt; im Web wird der Scanner nicht angeboten (bzw. die Aktion unterdrückt), und es werden keine Benachrichtigungen geplant. Die API (OpenFoodFacts) wird auf beiden Plattformen genutzt, sobald eine EAN eingegeben wurde. Die Web-Version kann zusätzlich in einer „reinen“ HTML-Form ausgeliefert werden, die dieselben Schlüssel im lokalen Speicher liest und eine vereinfachte Übersicht (Räume, Möbel, Produkte) ohne volle App-Runtime anzeigt – nützlich für schnelles Prüfen oder für Umgebungen, in denen nur statisches HTML erlaubt ist.

---

## Paketversionen (Auswahl)

Die Projektkonfiguration legt konkrete Versionen oder Versionsbereiche fest: sqflite in Version 2.3.x, path 1.8.x, mobile_scanner 3.2.x, http 1.1.x, Benachrichtigungs-Paket 16.1.x, intl 0.18.x, permission_handler 11.x, timezone 0.9.x, shared_preferences 2.2.x, WebView-Paket 4.4.x. Die genauen Versionen werden beim Auflösen der Abhängigkeiten in der Sperrdatei festgehalten. So bleibt das Projekt reproduzierbar: Ein anderer Rechner mit demselben Projektstand lädt dieselben Paketversionen.

---

## Titelleiste

Jede Hauptansicht hat eine Titelleiste. Inventar: „VorratsMeister“, rechts das Zahnrad für Einstellungen. Raum: Name des Raums. Möbel: Möbelname, darunter Raumname kleiner. Lagerortverwaltung: „Lagerorte“. Einstellungen: „Einstellungen“. Scanner: „Scan“. Browser-Tab: „Google Suche“. Die Leiste ist teal mit weißer Schrift; ein Zurück-Pfeil erscheint, wenn man von einer anderen Ansicht gekommen ist.

---

## Eingabefenster: gemeinsame Muster

Alle Eingabefenster sind modale Fenster in der Bildschirmmitte. Sie haben einen Titel oben, einen scrollbaren oder festen Inhalt in der Mitte und unten eine Reihe von Buttons (meist Abbrechen links, primäre Aktion rechts). Beim Bearbeiten eines bestehenden Eintrags kann ein zusätzlicher „Löschen“-Button in Rot erscheinen. Die Fenster schließen sich nach dem Tipp auf die primäre Aktion, sofern die Eingabe gültig ist (z. B. Name nicht leer, Verfallsdatum gewählt). Beim Laden von Räumen wird der Inhalt aktualisiert, sobald die Daten da sind, ohne das Fenster zu schließen.

---

## Raumvorschläge: Liste der Chips

Beim Anlegen eines neuen Raums werden Vorschlags-Chips angeboten: Wohnzimmer, Schlafzimmer, Küche, Badezimmer, Kinderzimmer 1 und 2, Arbeitszimmer, Gästezimmer, Flur, Diele, Esszimmer, Abstellkammer, Speisekammer, Balkon, Terrasse, Gäste-WC, Hauswirtschaftsraum, Kellerraum, Heizungsraum, Waschküche, Vorratsraum, Dachboden, Garage, Wintergarten, Ankleidezimmer, Hobbyraum, Werkstatt, Loggia, Fitnessraum, Musikzimmer. Jeder Chip trägt ein Icon (abgeleitet vom Namen) und beim Tipp wird der zugehörige Name ins Textfeld übernommen. Der Nutzer kann den Namen danach noch ändern oder von vornherein selbst tippen.

---

## Möbel-Typen: alle Optionen

Beim Anlegen eines Möbels kann der Typ gewählt werden: Regal (Shelf), Kühlschrank (Refrigerator), Schrank (Cupboard), Kiste (Box), Gefrierfach (Freezer). Jeder Typ hat ein festes Icon (Regal, Küche, Schiebetür, Kiste, Schneeflocke). Die Bezeichnung der Unterteilung kann aus einer langen Liste gewählt werden: Fach, Schublade, Auszug, Einschub, Ablage, Behälter, Einteilung, Kasten, Box, Sektion, Lagerfach, Segment. So kann man z. B. „Kühlschrank“ mit vier „Fächern“ oder ein „Regal“ mit „Schublade 1“, „Schublade 2“ anlegen.

---

## Bildanzeige bei Produkten

Wenn ein Produkt eine Bild-URL hat (von der OpenFoodFacts-API), wird in der Möbel-Detailansicht auf der Produktkarte ein Netzwerkbild geladen und angezeigt. Schlägt das Laden fehl (z. B. keine Verbindung, abgelaufene URL), wird ein Platzhalter angezeigt: ein helles Teal-Rechteck mit Icon und dem Produktnamen. Produkte ohne Bild-URL zeigen von vornherein diesen Platzhalter. So ist jede Karte immer sichtbar; es gibt keine leeren oder kaputten Bildbereiche ohne Fallback.

---

## Untere Navigation: Verhalten

Die untere Navigation hat zwei Einträge, „Inventar“ und „Google“. Beim Wechsel wird nicht eine neue Seite gepusht, sondern der angezeigte Index im Stapel geändert. Beide Bereiche (Inventar und Google) bleiben im Speicher; beim Zurückwechseln ist der vorherige Zustand (z. B. scrollte Position, geladene WebView) erhalten. Der aktuell ausgewählte Tab ist in Teal hervorgehoben; der andere in Grau. Es gibt keinen dritten Tab; Einstellungen und Lagerorte sind nur über die Inventar-Startseite (Zahnrad) erreichbar.

---

## Lokaler Webserver: Port und Fallbacks

Das Start-Skript für den lokalen Web-Test versucht, einen Server auf Port 1887 zu starten. Zuerst wird versucht, den Befehl npx (Node) mit dem Paket „serve“ zu nutzen und das Build-Web-Verzeichnis auf Port 1887 zu bedienen. Wenn npx nicht gefunden wird, wird versucht, Python mit dem Modul http.server zu starten und dasselbe Verzeichnis auf Port 1887 zu bedienen. Wenn weder npx noch Python verfügbar sind, wird ein in PowerShell eingebauter HTTP-Listener genutzt, der die Dateien aus dem Build-Web-Verzeichnis ausliefert; dabei werden die Ports 1887 bis 1895 nacheinander probiert, falls 1887 bereits belegt ist. Die im Skript ausgegebene URL (z. B. http://localhost:1887/) ist die, die der Nutzer im Browser öffnen soll.

---

## Build-Web-Skript: Ablauf

Das Web-Build wird durch ein Skript angestoßen. Es wird eine Browser-Ausgabe erzeugt und die Startseite bei Bedarf angepasst (volle App oder HTML-Übersicht).

---

## Kurzfassung der Pakete

Datenbank, Pfade, Barcode-Scanner, HTTP für OpenFoodFacts, lokale Benachrichtigungen, Datumsformat, Berechtigungen, Zeitzone, Web-Speicher, eingebetteter Browser.

---

## Android: keine weiteren Konfigurationen

Außer den genannten Berechtigungen (Kamera, Internet, Benachrichtigungen) sind keine weiteren Android-spezifischen Einstellungen erforderlich. Es gibt keine Hintergrunddienste, keine speziellen Broadcast-Empfänger und keine Abhängigkeit von Google Play Services für die Kernfunktionen (Datenbank, API, Benachrichtigungen). Die App funktioniert auch auf Geräten ohne Google-Dienste.

---

## Keine Cloud-Synchronisation

Alle Daten bleiben auf dem Gerät bzw. im Browser-Speicher. Es gibt keine Anmeldung, kein Konto und keine Synchronisation mit einem Server. Die OpenFoodFacts-API wird nur zum Abruf von Produktdaten (Name, Marke, Bild) genutzt; es werden keine Daten dorthin hochgeladen. Wer die App auf mehreren Geräten nutzt, hat auf jedem Gerät getrennte Daten.

---

## Zusammenfassung Teil 1

Teil 1 beschreibt den Zweck der App, alle installierten Pakete und ihre Rolle, die Android-Konfiguration (Berechtigungen, Icon, Aktivität), die OpenFoodFacts-API (URL, Ablauf, Fehlerfall), den Aufbau des Layouts (Titelleiste, leerer Zustand, Raster, Fenster, Farben, Icons), die Abläufe beim Start und beim Hinzufügen mit EAN, das Datenbank-Schema, Einheiten, Verfallsdatum, Lagerort-String, Theme, Scanner-Ablauf, Web vs. Handy, Installation/Build, Webserver-Fallbacks und weitere Details zu Fenstern, Raumvorschlägen, Möbeltypen, Bildanzeige und Navigation. Alles ohne Nennung von Dateinamen; nur Verhalten und Schritte.

---

## Schnellstart für Leser

Wer nur wissen will, was die App kann: Vorräte in Räumen und Möbeln mit Fächern verwalten; Produkte manuell oder per Barcode (EAN) anlegen; OpenFoodFacts für Name/Marke/Bild; Verfalls-Erinnerung zwei Tage vorher; auf Handy SQLite, im Web lokaler Speicher; zwei Tabs (Inventar und Google-WebView); Einstellungen und Lagerortverwaltung über das Zahnrad. Wer mehr will: Teil 1 und Teil 2 der Doku lesen.

---

## Hinweis auf Teil 2

Alle detaillierten Schritte, Datenflüsse, Benachrichtigungslogik, Web-Persistenz, Sonderfälle (keine Räume, API-Fehler, Löschen), Dropdown-Logik, Grid, Floating-Buttons, Navigation und Aktualisierung stehen in README-2.md. Dort wird jeder Ablauf in Einzelschritten erklärt, ohne auf Dateien oder Code-Struktur einzugehen.

---

*VorratsMeister – Dokumentation Teil 1 – Ende. Siehe README-2.md für alle Schritte im Detail (mind. 800 Zeilen gesamt).*
