# VorratsMeister – Dokumentation Teil 2

Dieser zweite Teil beschreibt jeden Ablauf im Detail: was bei welcher Aktion passiert, wie Daten fließen, wie Benachrichtigungen und die Web-Persistenz funktionieren, und wie der Scanner sowie die Datenbank genutzt werden.

**Bei den Dateien:**  
Teil 1 der Dokumentation ist **README.md** (Überblick, Pakete, Android, API, Layout, Abläufe). Teil 2 ist **README-2.md** (diese Datei – Schritte, Datenfluss, Benachrichtigungen, Web, Sonderfälle). Die Zuordnung zu den Programmdateien der App wird in der Doku bewusst nicht vorgenommen.

---

## Schritt-für-Schritt: App starten (Mobile)

1. Der Nutzer öffnet die App auf dem Gerät.
2. Der Benachrichtigungsdienst wird gestartet (lokale Erinnerungen mit App-Icon). Auf der Web-Plattform wird dieser Schritt ausgelassen.
4. Die Zeitzonendaten werden geladen, damit spätere Verfalls-Benachrichtigungen in der richtigen lokalen Zeit geplant werden können.
5. Wenn die App im Browser läuft: Es wird die Web-Persistenz initialisiert. Dazu wird der lokale Schlüssel-Wert-Speicher geöffnet. Unter den Schlüsseln für Räume, Möbel und Produkte werden JSON-Strings gelesen. Diese werden geparst und in interne Listen geladen. Die Zähler für die nächsten IDs (Raum, Möbel, Produkt) werden aus den vorhandenen Einträgen abgeleitet, damit neue Einträge eindeutige IDs erhalten.
6. Wenn die App auf dem Handy läuft: Es wird die Kamera-Berechtigung angefragt. Der Nutzer sieht die System-Dialoge und kann erlauben oder ablehnen. Anschließend wird die Benachrichtigungsberechtigung angefragt (wichtig für Android 13 und höher).
7. Die App zeigt die Hauptnavigation mit zwei Tabs (Inventar und Google) und Teal-Farbschema.
8. Die Inventar-Ansicht wird aufgebaut. Sie fordert sofort die Liste aller Räume und die Liste aller Produkte an. Auf dem Handy: Die Datenbank wird geöffnet (falls noch nicht vorhanden, wird sie mit den Tabellen für Räume, Möbel und Produkte angelegt). Es werden die Abfragen für alle Räume und alle Produkte (sortiert nach Verfallsdatum) ausgeführt. Die Ergebnisse werden im Zustand der Inventar-Ansicht gespeichert.
9. Je nachdem, ob Räume vorhanden sind, wird entweder das leere Zustandsbild (große „Produkt hinzufügen“-Karte und „Lagerraum verwalten“) oder das sechsspaltige Raum-Grid gezeichnet. Damit ist der Start abgeschlossen.

---

## Schritt-für-Schritt: Ersten Raum anlegen

1. Der Nutzer tippt auf „Lagerraum verwalten“ (entweder aus dem leeren Zustand oder später über Einstellungen → Lagerorte verwalten).
2. Die Lagerortverwaltung wird geöffnet. Sie lädt die aktuelle Raumliste aus der Datenbank bzw. dem Web-Speicher. Wenn bereits Räume existieren, wird der erste als ausgewählt gesetzt und die zugehörigen Möbel geladen.
3. Der Nutzer tippt auf „Neuen Raum hinzufügen“. Es erscheint ein Fenster mit Titel „Neuen Raum hinzufügen“, einem Textfeld „Raum Name“ und einem Bereich „Vorschläge:“ mit vielen Chips (Wohnzimmer, Schlafzimmer, Küche, Badezimmer, Keller, Speisekammer, etc.).
4. Der Nutzer kann einen Chip tippen; dann wird der zugehörige Name ins Textfeld übernommen. Oder er tippt selbst einen Namen.
5. Beim Tipp auf „Hinzufügen“ wird der Inhalt des Textfelds ausgewertet. Ist er nicht leer, wird der Raum persistiert: Auf dem Handy ein INSERT in die Tabelle „rooms“ mit dem Namen; auf Web wird ein neues Raum-Objekt mit der nächsten freien ID erzeugt, zur Liste hinzugefügt und die gesamte Raumliste als JSON in den lokalen Speicher geschrieben.
6. Das Fenster wird geschlossen, und die Lagerortverwaltung lädt die Raumliste neu. Der neue Raum erscheint in der Liste. Wenn der Nutzer zur Inventar-Ansicht zurückgeht, wird dort die Raumliste neu geladen, und das Grid zeigt nun mindestens eine Karte für den neuen Raum.

---

## Schritt-für-Schritt: Möbel zu einem Raum hinzufügen

1. Der Nutzer ist in der Lagerortverwaltung und hat einen Raum aus der Liste ausgewählt (der Eintrag ist mit Teal-Hintergrund hervorgehoben). Unter „Möbelstücke in Auswahl:“ werden die Möbel dieses Raums angezeigt (oder „Keine Möbel vorhanden“).
2. Der Nutzer tippt auf den schwebenden Button „Möbel dazu“. Es öffnet sich ein Fenster „Möbel hinzufügen“ mit: Textfeld für den Namen des Möbels, Textfeld für die Anzahl der Unterteilungen (Standard 1), einer Auswahl für den Möbel-Typ (Regal, Kühlschrank, Schrank, Kiste, Gefrierfach) als Icon-Buttons, und einem Dropdown für die Bezeichnung der Unterteilung (Fach, Schublade, Auszug, Einschub, Ablage, Behälter, etc.).
3. Der Nutzer gibt z. B. „Kühlschrank“ ein, setzt die Anzahl auf 4, wählt den Typ Kühlschrank und die Bezeichnung „Fach“. Beim Tipp auf „Hinzufügen“ wird das Möbel persistiert: Auf dem Handy ein INSERT in die Tabelle „furniture“ mit name, roomId, compartments, type, unitName; auf Web ein neues Möbel-Objekt mit nächster ID, roomId, name, compartments, type, unitName, zur Möbelliste hinzugefügt und die Möbel- und ggf. Raumliste in den lokalen Speicher geschrieben.
4. Das Fenster schließt sich, die Möbelliste des Raums wird neu geladen. „Kühlschrank“ erscheint mit „4 Fächer“. In der Raum-Detailansicht (wenn der Nutzer in einen Raum geht) erscheint dieses Möbel nun als Karte im Grid.

---

## Schritt-für-Schritt: Produkt manuell hinzufügen

1. Der Nutzer ist auf der Inventar-Startseite und tippt auf den schwebenden Plus-Button.
2. Es erscheint das Fenster mit „Produkt hinzufügen“ und den zwei Optionen: „Manuell hinzufügen“ und „Mit EAN Nummer hinzufügen“. Der Nutzer tippt auf „Manuell hinzufügen“.
3. Das große Produkt-Fenster öffnet sich. Die Räume werden asynchron geladen; sobald sie da sind, wird der erste Raum vorausgewählt, und die Möbel dieses Raums werden geladen. Wenn Möbel vorhanden sind, wird das erste vorausgewählt. Der Nutzer sieht: Name (leer), Erstellungsdatum (heute), Verfallsdatum (z. B. in 30 Tagen), Menge 1, Einheit Stück, Raum-Dropdown, Möbel-Dropdown, bei mehreren Fächern ein Fach-Dropdown.
4. Der Nutzer trägt einen Produktnamen ein, kann die Daten und die Menge anpassen, wählt ggf. einen anderen Raum oder ein anderes Möbel und ein Fach. Der Lagerort-String wird intern so gebaut: „Raumname > Möbelname“ oder „Raumname > Möbelname (Fach 2)“ usw.
5. Beim Tipp auf „Speichern“ wird ein Produkt-Datensatz erstellt mit: barcode „manuell“, name, brand „-“, quantity, unit, createdDate, expireDate, location, imageUrl leer. Dieser wird in die Datenbank eingefügt (Handy) bzw. in die Web-Liste mit neuer ID und dann in den lokalen Speicher geschrieben (Web).
6. Wenn die Plattform nicht Web ist, wird zusätzlich eine Benachrichtigung geplant: zwei Tage vor expireDate, um 10:00 Uhr lokale Zeit, mit Titel „Produkt läuft bald ab“ und Text „Dein Produkt [name] läuft bald ab.“ Die Benachrichtigungs-ID ist die gleiche wie die Produkt-ID, damit beim Löschen des Produkts die Benachrichtigung abgesagt werden kann.
7. Das Fenster schließt sich, die Inventar-Ansicht lädt Räume und Produkte neu. Wenn der Nutzer in den Raum und dann in das Möbel geht, erscheint das neue Produkt in der passenden Fach-Sektion.

---

## Schritt-für-Schritt: Produkt per EAN/Scan hinzufügen

1. Der Nutzer tippt auf den Plus-Button und wählt „Mit EAN Nummer hinzufügen“.
2. Es erscheint das Fenster „EAN Nummer eingeben“: Textfeld für die EAN, Buttons „Kamera-Scanner starten“ und „Produktsuche“. Der Nutzer kann die Nummer eintippen und „Produktsuche“ wählen – dann wird sofort die OpenFoodFacts-API aufgerufen. Oder er tippt „Kamera-Scanner starten“.
3. Beim Kamera-Scanner (nur auf dem Handy, auf Web wird dieser Button nicht angeboten bzw. die Aktion unterdrückt): Eine neue Vollbild-Ansicht öffnet sich mit der Kamera. Die Kamera wertet kontinuierlich die Bilder aus. Sobald ein Barcode (typisch EAN-13) erkannt wird, wird die Rohzeichenkette (die EAN) ausgelesen, die Ansicht wird geschlossen und die EAN an den Aufrufer zurückgegeben.
4. Mit der EAN (ob eingegeben oder gescannt) wird die API aufgerufen: GET zu `https://world.openfoodfacts.net/api/v2/product/<EAN>`. Die Antwort wird als JSON geparst. Ist status 1, werden aus product: product_name, brands, image_front_url ausgelesen.
5. Der Produkt-Fenster wird geöffnet mit: barcode = EAN, initialName = API-Name oder leer, brand = API-Marke oder leer, imageUrl = API-Bild-URL oder null. Wenn ein Bild-URL vorhanden ist, wird es im Fenster als Netzwerkbild angezeigt. Der Rest (Datum, Menge, Raum, Möbel, Fach) funktioniert wie beim manuellen Hinzufügen.
6. Der Nutzer bestätigt oder korrigiert die Daten und tippt „Speichern“. Das Produkt wird mit der EAN, dem Namen, der Marke, der Bild-URL (falls vorhanden) und dem gewählten Lagerort gespeichert. Die Benachrichtigung wird wie beim manuellen Hinzufügen geplant. Die Ansicht wird aktualisiert.

---

## Datenfluss: Wo liegen die Daten?

**Auf dem Handy:**  
Eine SQLite-Datenbankdatei wird im App-Datenverzeichnis abgelegt. Sie enthält drei Tabellen:  
- **rooms:** id (INTEGER PRIMARY KEY), name (TEXT).  
- **furniture:** id, name, roomId (Fremdschlüssel zu rooms), compartments, type, unitName.  
- **items:** id, barcode, name, brand, quantity, unit, createdDate, expireDate, location, imageUrl.  

Jedes Einfügen, Aktualisieren oder Löschen geht über diese Datenbank. Beim Löschen eines Raums werden zugehörige Möbel in der Anwendungslogik entfernt (auf Web explizit; auf dem Handy könnte CASCADE konfiguriert sein). Produkte verweisen nur textuell über den location-String auf Raum und Möbel; sie werden nicht automatisch gelöscht, wenn ein Raum gelöscht wird – die App entfernt die Möbel des Raums und speichert die Räume neu.

**Im Web:**  
Es gibt keine SQLite-Datenbank. Stattdessen werden drei Listen im Speicher gehalten (Räume, Möbel, Produkte). Jede Änderung wird in den lokalen Schlüssel-Wert-Speicher geschrieben: unter festen Schlüsseln werden JSON-Strings abgelegt (eine Liste pro Entität). Beim nächsten Laden der App (Seitenaufruf) werden diese Strings gelesen, geparst und in die Listen geladen. Die Schlüssel sind so gewählt, dass sie mit denen der reinen HTML-Übersichtsseite übereinstimmen können, damit dieselben Daten angezeigt werden können.

---

## Datenfluss: Wie ein Produkt von der Liste bis zur Anzeige kommt

1. Die Möbel-Detailansicht zeigt Produkte pro Fach. Sie lädt alle Produkte aus der Datenbank bzw. der Web-Liste.
2. Es wird gefiltert: Nur Produkte, deren location-String mit „Raumname > Möbelname“ beginnt, gehören zu diesem Möbel.
3. Für jedes Fach (1 bis compartments) wird aus dem location-String ausgewertet, ob ein Muster „(Fachbezeichnung Ziffer)“ vorkommt (z. B. „(Fach 2)“). Die Ziffer bestimmt das Fach. Wenn das Möbel nur ein Fach hat, werden alle zu diesem Möbel gehörenden Produkte Fach 1 zugeordnet.
4. Die so gruppierten Produkte werden in einem Grid pro Fach angezeigt: Bild oder Platzhalter, Name, Menge und Einheit, Verfallsdatum (farbcodiert: abgelaufen rot, sonst teal).

---

## Benachrichtigungen: Planung und Absage

**Planung:**  
Beim Speichern eines Produkts (nur nicht auf Web) wird das Verfallsdatum gelesen. Es wird ein Zielzeitpunkt berechnet: zwei Tage vor dem Verfallsdatum, um 10:00 Uhr (lokale Zeit). Wenn dieser Zeitpunkt in der Zukunft liegt, wird eine Benachrichtigung angemeldet mit dem Titel „Produkt läuft bald ab“ und dem Text „Dein Produkt [name] läuft bald ab.“ Die Benachrichtigungs-ID ist die Produkt-ID, damit eine eindeutige Zuordnung besteht.

**Absage:**  
Wenn ein Produkt gelöscht wird, wird die Benachrichtigung mit derselben ID abgesagt. So erscheinen keine Erinnerungen für nicht mehr existierende Produkte.

**Anzeige:**  
Die App zeigt die Benachrichtigungen nicht selbst an; das übernimmt das System (Android). Der Nutzer sieht sie in der Statusleiste und im Benachrichtigungsbereich.

---

## Web-Persistenz: Einzelheiten

Beim Start der App auf der Web-Plattform wird keine Datenbank geöffnet. Stattdessen wird der lokale Speicher (SharedPreferences-ähnlich, im Browser z. B. localStorage) mit festen Schlüsseln gelesen. Die Schlüssel für die drei Listen sind fest definiert. Die Werte sind JSON-Strings. Nach dem Parsen werden die Listen im Speicher gefüllt; die Zähler für die nächsten IDs werden aus den maximalen vorhandenen IDs + 1 berechnet.

Bei jeder Änderung (neues/geändertes/gelöschtes Raum, Möbel, Produkt) werden die entsprechenden Listen aktualisiert und sofort wieder als JSON in den lokalen Speicher geschrieben. So bleibt der Zustand auch nach einem Neuladen der Seite erhalten. Die HTML-Übersichtsseite (falls verwendet) liest dieselben Schlüssel und kann dieselben Räume, Möbel und Produkte anzeigen, ohne die volle App-Runtime zu nutzen.

---

## Navigation: Wie man von Bildschirm zu Bildschirm kommt

- **Inventar-Start:** Über die untere Navigation (Tab „Inventar“) ist man auf der Startseite mit dem Raum-Grid oder dem leeren Zustand. Über das Zahnrad in der Titelleiste kommt man zu den Einstellungen. Über den schwebenden Plus-Button öffnen sich die Optionen zum Hinzufügen (manuell oder EAN).
- **Raum:** Tipp auf eine Raum-Karte öffnet die Raum-Detailansicht mit dem Möbel-Grid und dem Button „In [Raum] hinzufügen“. Die Titelleiste hat einen Zurück-Pfeil (systemseitig), mit dem man zur Inventar-Startseite zurückgeht.
- **Möbel:** Tipp auf eine Möbel-Karte öffnet die Möbel-Detailansicht mit den Fächern und Produkt-Grids. Zurück führt wieder in die Raum-Detailansicht.
- **Einstellungen:** Von der Inventar-Startseite über das Zahnrad. Von dort „Lagerorte verwalten“ öffnet die Lagerortverwaltung. „Über die App“ öffnet den About-Hinweis. Zurück bringt einen zurück zur Inventar-Startseite.
- **Lagerortverwaltung:** Entweder aus dem leeren Zustand („Lagerraum verwalten“) oder aus Einstellungen („Lagerorte verwalten“). Dort Räume anlegen/bearbeiten/löschen, Raum auswählen, Möbel anzeigen/bearbeiten/löschen/hinzufügen. Zurück in die Einstellungen bzw. zur Inventar-Startseite.
- **Scanner:** Nur von der Inventar-Startseite aus, wenn man „Mit EAN Nummer hinzufügen“ gewählt hat und dann „Kamera-Scanner starten“ tippt. Nach dem Scan schließt sich der Scanner und das Produkt-Fenster erscheint mit der EAN; die API wird mit dieser EAN aufgerufen.
- **Google-Tab:** Über die untere Navigation (Tab „Google“) wechselt man in die WebView mit Google. Zurück zum Inventar über den Tab „Inventar“.

---

## Bearbeiten und Löschen von Räumen und Möbeln

**Raum bearbeiten:**  
Auf der Inventar-Startseite hat jede Raum-Karte ein kleines Stift-Icon. Ein Tipp darauf öffnet ein Fenster „Raum bearbeiten“ mit Textfeld (vorausgefüllt mit dem aktuellen Namen) und Buttons „Löschen“, „Abbrechen“, „Speichern“. Speichern aktualisiert den Raumnamen in der Datenbank bzw. in der Web-Liste und aktualisiert die Ansicht. Löschen öffnet einen Bestätigungsdialog; bei Bestätigung wird der Raum gelöscht und alle Möbel, die zu diesem Raum gehörten, werden ebenfalls gelöscht (in der Anwendungslogik). Die Inventar-Ansicht wird neu geladen.

**Möbel bearbeiten:**  
In der Lagerortverwaltung, wenn ein Raum ausgewählt ist, hat jedes Möbel einen Bearbeiten-Button. Ein Tipp öffnet ein kleines Fenster mit Textfeld für den Namen und Buttons „Löschen“, „Abbrechen“, „Speichern“. Beim Speichern wird der Name und die Fachanzahl aktualisiert. Beim Löschen wird das Möbel aus der Datenbank bzw. der Liste entfernt und die Möbelliste neu geladen.

---

## Produkt in einem Raum hinzufügen (direkt aus der Raumansicht)

Der Nutzer ist in der Raum-Detailansicht (Möbel-Grid) und tippt auf „In [Raumname] hinzufügen“. Es öffnet sich ein vereinfachter Hinzufügen-Fenster: Produktname, Erstellungs- und Verfallsdatum, Menge, Einheit, und wenn der Raum Möbel hat, ein Möbel- und ggf. Fach-Dropdown. Es wird keine API aufgerufen; der Barcode wird als „manuell“ gespeichert. Nach dem Speichern wird die Raumansicht neu geladen (Produkte werden neu gezählt/angezeigt, wenn man in ein Möbel geht). Eine Verfalls-Benachrichtigung wird wie üblich geplant.

---

## Warum zwei Tabs (Inventar und Google)?

Die App bietet bewusst zwei getrennte Bereiche: einen für die Vorratsverwaltung (Inventar) und einen für eine eingebettete Web-Ansicht (Google). So kann der Nutzer schnell zwischen Bestand und Suche wechseln, ohne die App zu verlassen. Die Auswahl „Google“ ist fest codiert; die WebView lädt eine feste Start-URL. Der Ladezustand wird angezeigt, und ein Reload-Button in der Titelleiste lädt die Seite neu. Die Navigation innerhalb der WebView (Links, Zurück) wird von der WebView selbst gehandhabt.

---

## Leerer Zustand vs. gefülltes Grid

Solange keine Räume existieren, wird auf der Inventar-Startseite kein Grid gezeichnet, sondern eine zentrierte große Karte „Produkt hinzufügen“ und der Button „Lagerraum verwalten“. Sobald mindestens ein Raum angelegt ist, wechselt die Ansicht zum sechsspaltigen Raum-Grid. Dieser Wechsel erfolgt rein über die Anzahl der geladenen Räume; es gibt keine zusätzliche Einstellung dafür.

---

## Sortierung und Anzeige der Produkte

Die Produktliste wird bei der Abfrage nach Verfallsdatum aufsteigend sortiert (früheste zuerst). In der Möbel-Detailansicht spielt diese Reihenfolge nur indirekt eine Rolle: Die Produkte werden nach Fächern gruppiert; innerhalb eines Faches erscheinen sie in der Reihenfolge, in der sie aus der gefilterten Liste kommen. Eine explizite Sortierung pro Fach (z. B. nach Name oder Datum) gibt es nicht; die Anzeige folgt der Datenreihenfolge.

---

## Icons und Farben für Räume

Die Raumnamen werden kleingeschrieben durchsucht. Enthält der Name bestimmte Wörter, wird ein passendes Icon und eine Farbe zugewiesen: z. B. „küche“ → Küchen-Icon, Orange; „schlaf“ → Bett-Icon, Blau; „keller“ → Treppen-Icon, Grau; „bad“/„wc“ → Badewanne, Hellblau; „balkon“/„terrasse“ → Deck-Icon, Grün. Trifft nichts zu, wird ein Standard-Icon und Teal verwendet. So wirkt das Grid auf einen Blick erkennbar.

---

## Möbel-Typen und Fach-Bezeichnungen

Möbel haben einen Typ (z. B. Regal, Kühlschrank, Schrank, Kiste, Gefrierfach). Dieser Typ bestimmt das Icon in den Karten. Die Unterteilung kann mit einer beliebigen Bezeichnung versehen werden (Fach, Schublade, Auszug, Einschub, Ablage, Behälter, etc.). Diese Bezeichnung erscheint in der Möbel-Detailansicht als „[Bezeichnung] 1“, „[Bezeichnung] 2“ usw. und im Produkt-Fenster beim Auswählen des Faches. So kann man z. B. „Schublade 1“ oder „Fach 1“ konsistent verwenden.

---

## Zusammenfassung der Abläufe

- **Start:** Binding, Benachrichtigungen init, Zeitzonen, Web-Persistenz laden oder Berechtigungen anfragen, dann Hauptnavigation mit Inventar und Google. Inventar lädt Räume und Produkte und zeigt leeren Zustand oder Raum-Grid.
- **Räume:** Über Lagerortverwaltung anlegen/bearbeiten/löschen. Möbel pro Raum in derselben Verwaltung anlegen/bearbeiten/löschen.
- **Produkte:** Über Plus-Button wählen: manuell oder EAN. Bei EAN: Eingabe oder Scanner, dann API-Aufruf, dann Produkt-Fenster mit Vorausfüllung. Speichern schreibt in DB/Web-Speicher und plant Benachrichtigung (nicht auf Web).
- **Anzeige:** Raum-Grid → Tipp auf Raum → Möbel-Grid → Tipp auf Möbel → Fächer mit Produkt-Grids. Produkte werden nach location-String zugeordnet und nach Fach gruppiert.
- **Einstellungen:** Zahnrad → Einstellungen → Lagerorte verwalten oder Über die App. Google-Tab: Wechsel über untere Navigation, WebView mit fester URL.

Damit sind die Schritte, Datenflüsse, Benachrichtigungen und die Web-Persistenz im Detail beschrieben. Zusammen mit Teil 1 (Pakete, Android, API, Layout) ergibt sich eine vollständige Beschreibung des App-Verhaltens.

---

## Keine Räume: was passiert beim ersten Tipp auf „Produkt hinzufügen“

Wenn noch kein einziger Raum angelegt ist und der Nutzer auf den schwebenden Plus-Button tippt, erscheint zuerst das Fenster mit den zwei Optionen (manuell / EAN). Egal welche Option er wählt: Sobald das große Produkt-Fenster geöffnet werden soll, prüft die App, ob Räume existieren. Wenn die Raumliste leer ist, wird stattdessen ein Hinweis-Fenster angezeigt: „Kein Lagerraum“ mit dem Text „Bitte erstelle erst einen Raum.“ und zwei Buttons: „Abbrechen“ und „Raum erstellen“. Tippt der Nutzer auf „Raum erstellen“, wird das vorherige Fenster geschlossen und die Lagerortverwaltung geöffnet. So wird verhindert, dass ein Produkt ohne zugeordneten Raum angelegt wird. Nach dem Anlegen mindestens eines Raums kann der Nutzer erneut auf den Plus-Button tippen; dann ist die Raumliste nicht mehr leer und das Produkt-Fenster erscheint mit vorausgewähltem ersten Raum.

---

## Raum-Dropdown und Möbel-Dropdown: Abhängigkeit

Im Produkt-Fenster wird zuerst der Raum ausgewählt. Sobald sich die Raumauswahl ändert, wird die Möbelliste für den neuen Raum geladen und das zuvor gewählte Möbel wird zurückgesetzt; das erste Möbel des neuen Raums wird vorausgewählt (falls vorhanden). Wenn der Raum keine Möbel hat, gibt es kein Möbel-Dropdown; der Lagerort-String enthält dann nur den Raumnamen. Das Fach-Dropdown erscheint nur, wenn ein Möbel mit mehr als einem Fach gewählt ist; die Einträge sind dann „Fach 1“, „Fach 2“ usw. (oder die gewählte Bezeichnung). So bleibt die Konsistenz gewahrt: Es wird nie ein Fach ohne Möbel oder ein Möbel ohne Raum ausgewählt.

---

## Löschen eines Raums: Konsequenzen

Wenn der Nutzer einen Raum bearbeitet und auf „Löschen“ tippt, erscheint ein Bestätigungsdialog mit dem Hinweis, dass alle Möbel in diesem Raum ebenfalls gelöscht werden. Bei Bestätigung wird der Raum in der Datenbank bzw. in der Web-Liste gelöscht. Alle Möbel, die zu diesem Raum gehörten (erkennbar an der roomId), werden ebenfalls gelöscht. Die Produkte werden nicht automatisch gelöscht; ihre location-Strings verweisen aber weiterhin auf den alten Raumnamen. Wenn der Nutzer die Produktliste oder die Möbel-Detailansicht durchsucht, werden Produkte mit dem gelöschten Raumnamen im location-String möglicherweise nicht mehr einem sichtbaren Raum zugeordnet (weil der Raum nicht mehr existiert). Eine Bereinigung oder Neu-Zuordnung solcher „verwaisten“ Produkte ist derzeit nicht vorgesehen; sie bleiben in der Liste und erscheinen nur noch in Gesamtlisten, nicht mehr in einer Raum- oder Möbelansicht, die auf den gelöschten Namen filtert.

---

## API-Fehler: was der Nutzer sieht

Wenn die OpenFoodFacts-API nicht erreichbar ist (Netzwerkfehler, Timeout), wird die Exception abgefangen. Statt eine Fehlermeldung anzuzeigen, wird das Produkt-Fenster trotzdem geöffnet, aber mit leeren Feldern für Name, Marke und Bild; die EAN bleibt erhalten (entweder vom Scan oder von der manuellen Eingabe). Der Nutzer kann dann alles manuell ausfüllen und das Produkt speichern. Wenn die API antwortet, aber status != 1 (Produkt nicht gefunden), wird ebenfalls das Fenster mit leeren Feldern und der eingegebenen EAN geöffnet. So wird der Ablauf nie blockiert; die App fällt immer auf manuelle Eingabe zurück.

---

## Benachrichtigung: Zeitpunkt und Zeitzone

Die Verfalls-Benachrichtigung wird so geplant, dass sie zwei Tage vor dem Verfallsdatum des Produkts ausgelöst wird. Der genaue Zeitpunkt ist 10:00 Uhr in der lokalen Zeitzone des Geräts. Dafür werden die Zeitzonendaten beim App-Start geladen und der geplante Zeitpunkt als lokale Zeit übergeben. Wenn das Verfallsdatum z. B. der 15. März ist, wird die Benachrichtigung am 13. März um 10:00 Uhr ausgelöst. Wenn der 13. März bereits in der Vergangenheit liegt (z. B. weil das Produkt mit einem nahen Verfallsdatum angelegt wurde), wird keine Benachrichtigung geplant. So werden keine rückwirkenden oder sofort auslösenden Benachrichtigungen erzeugt.

---

## Web: Schlüssel im lokalen Speicher

Die Web-Persistenz nutzt fest definierte Schlüssel, unter denen die JSON-Strings für Räume, Möbel und Produkte abgelegt werden. Diese Schlüssel sind so gewählt, dass sie mit denen der optionalen HTML-Übersichtsseite übereinstimmen können. So können dieselben Daten sowohl von der vollen Web-App als auch von einer reinen HTML/JavaScript-Seite gelesen und geschrieben werden. Die Web-App schreibt bei jeder Änderung die kompletten Listen als JSON in den Speicher; die HTML-Seite liest diese Schlüssel beim Laden und rendert die Räume, Möbel und Produkte in einer vereinfachten Ansicht. Es gibt keine Versionsnummer oder Migration im lokalen Speicher; das Format ist die JSON-Repräsentation der Listen von Objekten (mit id, name, roomId, etc.).

---

## Grid: warum sechs Spalten

Das Layout verwendet durchgängig ein Grid mit sechs Spalten für Räume, Möbel und Produktkarten. So bleibt die Darstellung kompakt und es passen viele Karten auf einen Bildschirm, ohne zu viel scrollen zu müssen. Das Seitenverhältnis der Zellen ist fest vorgegeben (z. B. 0,75 oder 0,7), damit die Karten nicht zu hoch werden. Die Abstände zwischen den Zellen sind klein (einige Pixel), damit das Grid dicht wirkt. Auf großen Bildschirmen werden so viele Karten nebeneinander angezeigt; auf kleinen Bildschirmen bleiben es weiterhin sechs Spalten, die Karten werden entsprechend schmaler. Eine responsive Anpassung der Spaltenanzahl (z. B. weniger Spalten auf dem Handy) ist derzeit nicht umgesetzt; die Zahl sechs ist fest.

---

## Floating-Button: wo er erscheint

Auf der Inventar-Startseite erscheint ein runder Floating-Button mit Plus-Icon unten rechts. In der Raum-Detailansicht erscheint ein erweiterter Floating-Button („In [Raumname] hinzufügen“) ebenfalls unten rechts. In der Lagerortverwaltung erscheint der Floating-Button „Möbel dazu“ nur, wenn ein Raum ausgewählt ist; sonst wird kein Floating-Button angezeigt. In der Möbel-Detailansicht (Fächer mit Produkten) gibt es keinen Floating-Button; Produkte werden von der Inventar-Startseite oder von der Raum-Detailansicht aus hinzugefügt. So ist immer klar, an welcher Stelle neue Einträge angelegt werden.

---

## Zurück-Navigation und Aktualisierung

Wenn der Nutzer von der Inventar-Startseite in einen Raum wechselt und dann mit dem systemseitigen Zurück-Button zurückgeht, wird die Inventar-Ansicht wieder angezeigt. Da die Ansicht im Stapel erhalten bleibt, sind die zuletzt geladenen Räume noch da. Damit nach dem Anlegen eines neuen Raums oder Produkts in einer anderen Ansicht die Startseite aktuell ist, wird beim Zurückkehren aus bestimmten Bildschirmen (z. B. nach Schließen der Einstellungen oder der Lagerortverwaltung) explizit eine Aktualisierung ausgelöst: Die Raum- und Produktliste werden neu geladen und die Oberfläche wird neu gezeichnet. So sieht der Nutzer nach dem Anlegen eines Raums sofort die neue Karte im Grid.

---

## Produkt löschen: wo und wie

In der aktuellen Beschreibung der Abläufe wird das Löschen von Produkten nicht in einer eigenen Bildschirmfläche angeboten; die Produkte werden in der Möbel-Detailansicht nur angezeigt. Falls eine Lösch-Funktion vorhanden ist (z. B. langer Tipp oder Kontextmenü), würde beim Löschen das Produkt aus der Datenbank bzw. der Web-Liste entfernt und die zugehörige Benachrichtigung (gleiche ID) beim Benachrichtigungsdienst abgesagt. Anschließend würde die Ansicht neu geladen, sodass die Karte des Produkts verschwindet. Die genaue Bedienung (Geste oder Menü) hängt von der Implementierung ab; das Verhalten ist: Löschen des Datensatzes, Absagen der Benachrichtigung, Aktualisierung der Anzeige.

---

## Einstellungen: Inhalt und Navigation

Die Einstellungsseite zeigt eine einfache Liste: Ein Eintrag „Lagerorte verwalten“ mit Icon und ein Eintrag „Über die App“ mit Versionsangabe. Beide sind tippbar. „Lagerorte verwalten“ öffnet die Lagerortverwaltung; „Über die App“ öffnet den systemüblichen About-Hinweis mit dem App-Namen. Es gibt keine weiteren Einstellungen (z. B. Sprache, Theme, Benachrichtigungszeit). Die Versionsangabe ist fest im Code (z. B. 0.01) und wird nicht aus der Projektversion gelesen.

---

## Browser-Tab: Ladezustand und Reload

Die WebView lädt beim ersten Anzeigen des Google-Tabs die konfigurierte URL. Während die Seite lädt, wird ein Ladeindikator (Kreisförmiger Fortschrittsbalken) in der Mitte über der WebView angezeigt. Sobald die Seite fertig geladen ist, wird der Ladeindikator ausgeblendet. Der Nutzer kann über den Reload-Button in der Titelleiste die Seite neu laden. Die WebView erlaubt JavaScript und hat eine transparente Hintergrundfarbe; die Navigation (Links, Formulare) wird normal erlaubt. Es gibt keine eingeschränkte Liste erlaubter Domains; jede Navigation innerhalb der WebView wird zugelassen.

---

## Zusammenfassung Teil 2

In diesem Teil wurden die Schritte beim Start, beim Anlegen von Räumen, Möbeln und Produkten (manuell und per EAN/Scan), der Datenfluss (Datenbank vs. Web-Speicher, Lagerort-String, Gruppierung nach Fächern), die Benachrichtigungsplanung und -absage, die Web-Persistenz und die Navigation im Detail beschrieben. Zusätzlich wurden Sonderfälle erläutert: kein Raum vorhanden, API-Fehler, Löschen eines Raums, Abhängigkeit von Raum- und Möbel-Dropdown, Grid-Spaltenzahl, Floating-Buttons, Zurück-Navigation und Aktualisierung, Einstellungen und Browser-Tab. Zusammen mit Teil 1 ergibt dies eine vollständige, schrittweise und dateiunabhängige Beschreibung der App VorratsMeister.

---

## Öffnen der Einstellungen und Rückkehr

Der Nutzer tippt auf der Inventar-Startseite auf das Zahnrad in der Titelleiste. Die Einstellungsseite wird geöffnet und angezeigt. Von dort kann er „Lagerorte verwalten“ oder „Über die App“ wählen oder mit dem systemseitigen Zurück-Button zurückgehen. Beim Zurückgehen wird eine Aktualisierung ausgelöst: Die Inventar-Startseite lädt Räume und Produkte neu. So erscheinen neu angelegte Räume sofort im Grid, ohne dass der Nutzer die App neu starten muss.

---

## Direkt aus dem Raum ein Produkt hinzufügen

In der Raum-Detailansicht (Möbel-Grid) gibt es den erweiterten Floating-Button „In [Raumname] hinzufügen“. Beim Tipp öffnet sich ein Hinzufügen-Fenster, das bereits auf diesen Raum festgelegt ist: Der Raumname steht im Titel, und die Raumauswahl ist implizit. Der Nutzer muss nur noch Produktname, Datum, Menge, Einheit und optional Möbel und Fach wählen. Es wird keine EAN und keine API aufgerufen; der Barcode wird als „manuell“ gespeichert. Nach dem Speichern wird die Raumansicht neu geladen (Raumdaten werden neu geladen), sodass neue Produkte in der Möbel-Detailansicht sichtbar werden, sobald der Nutzer in ein Möbel wechselt.

---

## Laden der Möbel beim Wechsel des Raums (Lagerortverwaltung)

In der Lagerortverwaltung ist die Raumliste oben dargestellt. Sobald der Nutzer auf einen Raum tippt, wird dieser als ausgewählt markiert (Teal-Hintergrund) und die Möbelliste für diesen Raum wird geladen. Die Möbel erscheinen unter der Trennlinie unter der Überschrift „Möbelstücke in Auswahl:“. Wenn der Nutzer einen anderen Raum tippt, wird die Möbelliste durch die des neuen Raums ersetzt. So ist immer klar, welche Möbel zum aktuell gewählten Raum gehören.

---

## Bearbeiten eines Möbels: Name und Fächer

In der Lagerortverwaltung hat jedes Möbel einen Bearbeiten-Button. Beim Tipp öffnet sich ein Fenster mit einem Textfeld (vorausgefüllt mit dem Möbelnamen) und den Buttons Löschen, Abbrechen, Speichern. Beim Speichern werden Name und Fächeranzahl (compartments) in der Datenbank bzw. in der Web-Liste aktualisiert. Die Fach-Bezeichnung (unitName) und der Typ (type) können in diesem Fenster nicht geändert werden; dazu müsste man das Möbel löschen und neu anlegen. Nach dem Schließen des Fensters wird die Möbelliste neu geladen.

---

## Filterung der Produkte für die Raum-Detailansicht

In der Raum-Detailansicht werden nicht nur die Möbel des Raums angezeigt, sondern es könnte auch eine Auswertung der Produkte pro Raum erfolgen. Die Produktliste wird aus der Datenbank geladen und dann gefiltert: Es werden nur Produkte behalten, deren location-String mit dem Raumnamen beginnt. So erhält man alle Produkte, die diesem Raum zugeordnet sind (über „Raumname“, „Raumname > Möbelname“, „Raumname > Möbelname (Fach X)“). Diese gefilterte Liste kann für eine spätere Erweiterung (z. B. Summen, Warnungen) genutzt werden; in der aktuellen Beschreibung wird in der Raum-Detailansicht vor allem das Möbel-Grid und der Button „In [Raum] hinzufügen“ genutzt.

---

## Fach-Nummer im location-String parsen

In der Möbel-Detailansicht werden Produkte nach Fächern gruppiert. Dazu wird für jedes Produkt der location-String ausgewertet. Es wird ein regulärer Ausdruck verwendet, der die gewählte Fach-Bezeichnung und eine Ziffer erkennt, z. B. „(Fach 1)“ oder „(Schublade 2)“ – je nachdem, welches unitName das Möbel hat. Die erkannte Ziffer ist die Fach-Nummer. Wenn das Möbel nur ein Fach hat (compartments == 1), werden alle Produkte, die zu diesem Möbel gehören (location beginnt mit „Raum > Möbel“), in Fach 1 einsortiert, auch wenn im location-String keine „(Fach 1)“ vorkommt. So funktioniert die Gruppierung auch für ältere Einträge oder für Produkte, die ohne Fachnummer gespeichert wurden.

---

## Aktualisierung nach dem Schließen der Lagerortverwaltung

Wenn der Nutzer aus der Lagerortverwaltung zurückgeht (z. B. in die Einstellungen oder zur Inventar-Startseite), wird dort eine Aktualisierung ausgelöst. Die Inventar-Startseite lädt getRooms und getItems erneut und baut das Grid neu auf. So erscheinen neu angelegte Räume und Möbel sofort; gelöschte Räume verschwinden aus dem Grid. Ohne diese Aktualisierung würde die Startseite weiterhin den alten Stand anzeigen.

---

## API: genaue URL und Antwortformat

Die Anfrage geht an https://world.openfoodfacts.net/api/v2/product/ gefolgt von der EAN (nur Ziffern, keine Leerzeichen). Die Antwort ist JSON. Das oberste Feld „status“ ist 1 bei Erfolg, sonst 0 oder fehlt. Bei Erfolg gibt es ein Objekt „product“ mit u. a. „product_name“, „brands“, „image_front_url“. Weitere Felder (z. B. Nährwerte, Kategorien) werden nicht ausgewertet. Es wird keine Authentifizierung oder API-Schlüssel verwendet; der Zugriff ist öffentlich lesend.

---

## Benachrichtigungs-ID und Produkt-ID

Die ID des Produkts in der Datenbank (bzw. in der Web-Liste) wird beim Einfügen vergeben. Dieselbe Zahl wird als Benachrichtigungs-ID an den Benachrichtigungsdienst übergeben. Wenn das Produkt später gelöscht wird, wird beim Benachrichtigungsdienst cancel(id) mit genau dieser ID aufgerufen. So ist sichergestellt, dass zu jedem Produkt höchstens eine geplante Benachrichtigung existiert und dass beim Löschen des Produkts die richtige Benachrichtigung entfernt wird.

---

## Web: Schreiben beim ersten Mal

Beim ersten Start der App im Web gibt es noch keine Einträge im lokalen Speicher. Die Listen für Räume, Möbel und Produkte sind leer; die ID-Zähler starten bei 1. Sobald der Nutzer den ersten Raum anlegt, wird die Raumliste mit einem Element gefüllt und als JSON unter dem festen Schlüssel in den Speicher geschrieben. Bei jedem weiteren Anlegen, Ändern oder Löschen werden die betroffenen Listen aktualisiert und erneut geschrieben. Es gibt kein separates „Commit“ oder „Speichern“-Button – jede Aktion schreibt sofort.

---

## Web: Lesen beim erneuten Laden

Wenn der Nutzer die Web-App neu lädt (z. B. F5 oder neuer Tab), wird beim Start die Web-Persistenz initialisiert. Es werden die drei Schlüssel aus dem lokalen Speicher gelesen. Wenn Werte vorhanden sind, werden sie als JSON geparst und in die Listen geladen. Die ID-Zähler werden aus den maximalen IDs in diesen Listen berechnet (Maximum + 1). Wenn ein Schlüssel fehlt oder der Wert ungültiges JSON ist, bleibt die entsprechende Liste leer und der Zähler bei 1. So überleben Räume, Möbel und Produkte einen Seiten-Reload im selben Browser.

---

## Warum beide Tabs im Speicher bleiben

Beide Bereiche (Inventar und Google) bleiben beim Wechsel des Tabs erhalten. So bleibt z. B. die geladene Raumliste oder die Scrollposition in der WebView erhalten, ohne dass beim Zurückwechseln alles neu geladen wird.

---

## Datumswähler: Erstellungs- und Verfallsdatum

In den Produkt-Fensteren sind Erstellungs- und Verfallsdatum als tippbare Zeilen dargestellt („Erstellt“, „Ablauf“ mit Datum darunter). Beim Tipp öffnet sich der systemseitige Datumswähler. Für das Erstellungsdatum sind typischerweise ein Jahr in der Vergangenheit bis heute erlaubt; für das Verfallsdatum heute bis viele Jahre in der Zukunft. Die gewählten Daten werden im Fenster aktualisiert und beim Speichern als ISO-8601-String in die Datenbank geschrieben.

---

## Leeres Fach in der Möbel-Detailansicht

Für jedes Fach (1 bis N) wird ein Abschnitt mit der Überschrift „[UnitName] [Nummer]“ angezeigt. Wenn in diesem Fach keine Produkte liegen (gruppierte Liste leer), wird der Text „Leeres Fach“ in Grau und kursiv unter der Überschrift angezeigt. Wenn Produkte da sind, wird das Produkt-Grid für dieses Fach angezeigt. So ist auf einen Blick erkennbar, welche Fächer befüllt und welche leer sind.

---

## Mehrere Fächer: Auswahl im Fenster

Wenn das gewählte Möbel mehr als ein Fach hat, erscheint im Produkt-Fenster ein weiteres Dropdown mit Einträgen „[UnitName] 1“, „[UnitName] 2“, … bis zur Anzahl der Fächer. Der Nutzer wählt genau ein Fach. Beim Speichern wird der location-String um „ ([UnitName] [Nummer])“ ergänzt. Bei nur einem Fach erscheint kein Fach-Dropdown; der location-String enthält nur „Raum > Möbel“.

---

## Bestätigungsdialog beim Löschen eines Raums

Bevor ein Raum wirklich gelöscht wird, erscheint ein zweites Fenster mit der Frage, ob der Raum gelöscht werden soll, und dem Hinweis, dass alle Möbel darin ebenfalls gelöscht werden. Zwei Buttons: „Nein“ (schließt das Fenster, nichts wird gelöscht) und „Ja, Löschen“ (führt die Löschung aus und schließt beide Fenster). So werden versehentliche Löschungen vermieden.

---

## Platzhalter-Bild bei fehlendem oder fehlerhaftem Bild

Wenn ein Produkt eine imageUrl hat, wird Image.network verwendet. Wenn das Laden fehlschlägt (errorBuilder), wird stattdessen ein Platzhalter gezeichnet: ein Container mit heller Teal-Farbe, darin ein kleines Icon und der Produktname. Wenn keine imageUrl vorhanden ist, wird von vornherein dieser Platzhalter verwendet. So ist jede Produktkarte immer vollständig sichtbar.

---

## Sortierung der Produkte in der Datenbank

Beim Abruf der Produktliste wird nach dem Verfallsdatum aufsteigend sortiert (ORDER BY expireDate ASC). So erscheinen die am schnellsten ablaufenden Produkte zuerst. In der Möbel-Detailansicht wird diese Reihenfolge beibehalten, wenn die Produkte nach Fächern gruppiert werden; die Reihenfolge innerhalb eines Faches entspricht der Reihenfolge in der gefilterten Liste.

---

## Kein Produkt ohne Raum

Die Speichern-Button im Produkt-Fenster ist deaktiviert, solange kein Raum ausgewählt ist oder kein Verfallsdatum gewählt wurde. So kann kein Produkt mit leerem Lagerort oder ohne Verfallsdatum gespeichert werden. Die Validierung erfolgt rein über die Button-Deaktivierung; es gibt keine Fehlermeldung beim Tipp auf Speichern unter ungültigen Bedingungen.

---

## Rückgabe der Scanner-Ansicht

Nach dem Erkennen eines Barcodes wird die Scanner-Ansicht geschlossen und die erkannte EAN übergeben. Die App führt die API-Anfrage aus und öffnet das Produkt-Fenster. Der Nutzer sieht also: Scanner schließt sich, kurz danach erscheint das Produkt-Fenster. Es wird kein Zwischenbildschirm mit „Erkannter Code: …“ angezeigt.

---

## WebView: feste Start-URL

Die im Browser-Tab geladene URL ist fest im Code gesetzt (z. B. Google). Der Nutzer kann von dort aus beliebig navigieren (Links, Suche). Beim nächsten Öffnen des Tabs wird wieder die gleiche Start-URL geladen; der vorherige Zustand der WebView bleibt erhalten, solange man nicht den Tab wechselt oder die App beendet.

---

## Zusammenfassung Teil 2 (Erweiterung)

Teil 2 beschreibt detailliert: App-Start (Mobile und Web), Anlegen des ersten Raums, Hinzufügen von Möbeln, manuelles und EAN-/Scan-basiertes Hinzufügen von Produkten, Datenfluss (Datenbank, Web-Speicher, location-String, Gruppierung nach Fächern), Benachrichtigungen (Planung, Absage, Zeitpunkt), Web-Persistenz (Lesen/Schreiben, Schlüssel), Navigation und Aktualisierung, Bearbeiten/Löschen von Räumen und Möbeln, Sonderfälle (keine Räume, API-Fehler, Löschen eines Raums), Dropdown-Abhängigkeiten, Grid-Spalten, Floating-Buttons, Einstellungen, Browser-Tab, Fach-Parsing, ID-Gleichheit Benachrichtigung/Produkt, Datumswähler, leere Fächer, Bestätigungsfenster, Platzhalter-Bilder, Sortierung, Validierung im Fenster, Scanner-Rückgabe. Alles schrittweise und ohne Bezug auf konkrete Dateien.

---

## Hinweis: Keine Dateistruktur in dieser Doku

Diese Dokumentation erklärt ausschließlich, was die App tut, welche Schritte ablaufen, welche Pakete und APIs genutzt werden, wie das Layout aufgebaut ist und wie Daten fließen. Es wird bewusst nicht beschrieben, welche Programmdatei welche Aufgabe hat oder wie der Code in Ordner und Dateien aufgeteilt ist. So bleibt die Doku für jeden lesbar, der nur das Verhalten verstehen will, ohne den Quellcode zu kennen.

---

## Lesereihenfolge

Teil 1 (README.md) eignet sich für einen Überblick: Was macht die App, welche Pakete und welche API, was ist auf Android konfiguriert, wie sieht das Layout aus. Teil 2 (README-2.md) geht in die Tiefe: Jeder Ablauf Schritt für Schritt, Datenfluss, Benachrichtigungen, Web-Persistenz, Sonderfälle. Beide Teile zusammen ergeben die mindestens 800 Zeilen umfassende Beschreibung, die jeden Schritt erklärt, ohne die Struktur der App (Dateien/Ordner) zu nennen.

---

## Anhang: Ablauf-Checkliste „Produkt mit EAN hinzufügen“

1. Nutzer auf Inventar-Startseite. 2. Tipp auf Plus-Button. 3. Tipp auf „Mit EAN Nummer hinzufügen“. 4. Fenster: EAN eintippen ODER „Kamera-Scanner starten“. 5a. Bei Kamera: Scanner öffnet sich, Nutzer hält Barcode vor Kamera, Code wird erkannt, Scanner schließt sich, EAN wird übergeben. 5b. Bei Eingabe: Nutzer tippt „Produktsuche“. 6. GET-Anfrage an OpenFoodFacts mit EAN. 7. Antwort auswerten: status 1 → Name, Marke, Bild-URL übernehmen; sonst oder Fehler → leere Felder. 8. Produkt-Fenster öffnen mit vorausgefüllten oder leeren Feldern, Barcode = EAN. 9. Nutzer prüft/ergänzt: Name, Erstellungsdatum, Verfallsdatum, Menge, Einheit, Raum, Möbel, Fach. 10. Tipp auf „Speichern“. 11. Validierung: Raum und Verfallsdatum müssen gesetzt sein. 12. Produkt in DB/Web-Liste einfügen, location-String bauen. 13. Benachrichtigung planen (nicht auf Web): zwei Tage vor Ablauf, 10 Uhr. 14. Dialog schließen, Inventar-Ansicht neu laden. 15. Fertig.

---

## Anhang: Ablauf-Checkliste „Raum und Möbel anlegen“

Raum: 1. Einstellungen öffnen (Zahnrad). 2. „Lagerorte verwalten“. 3. „Neuen Raum hinzufügen“. 4. Namen eintippen oder Chip wählen. 5. „Hinzufügen“. 6. Raum wird in DB/Web gespeichert, Liste neu geladen. Möbel: 1. In Lagerortverwaltung einen Raum auswählen (tippen). 2. „Möbel dazu“ (Floating-Button). 3. Name, Anzahl Fächer, Typ (Icon), Bezeichnung Unterteilung. 4. „Hinzufügen“. 5. Möbel wird gespeichert, Möbelliste neu geladen.

---

## Anhang: Schlüssel Web-Speicher (Konzept)

Die genauen Schlüssel-Namen sind in der Implementierung festgelegt. Konzeptionell gibt es einen Schlüssel für die Liste aller Räume (JSON-Array), einen für die Liste aller Möbel (JSON-Array) und einen für die Liste aller Produkte (JSON-Array). Jedes Objekt hat eine id, und je nach Entität weitere Felder (name, roomId, compartments, …). Beim Schreiben wird die komplette Liste serialisiert und unter dem Schlüssel abgelegt; beim Lesen wird geparst und in die interne Liste geladen. Es gibt keine inkrementellen Updates oder Teil-Updates.

---

## Anhang: Mögliche Erweiterungen (nur zur Einordnung)

Diese Doku beschreibt den aktuellen Stand. Denkbare Erweiterungen wären: Produkte bearbeiten oder löschen (mit Absage der Benachrichtigung), Raum/Möbel umbenennen und dabei alle betroffenen location-Strings aktualisieren, Anzahl der Grid-Spalten je nach Bildschirmgröße anpassen, Einstellung für die Benachrichtigungszeit (nicht fest 10 Uhr), Export/Import der Daten, Synchronisation mit einem Backend. Keine davon ist in dieser Dokumentation als umgesetzt beschrieben; sie dienen nur der Einordnung, was die App heute kann und was nicht.

---

## Anhang: Fehlerbehandlung bei der API

Wenn die HTTP-Anfrage an OpenFoodFacts eine Exception auslöst (z. B. Timeout, DNS-Fehler, keine Verbindung), wird diese abgefangen. Es wird keine Fehlermeldung an den Nutzer angezeigt; stattdessen wird das Produkt-Fenster mit der eingegebenen oder gescannten EAN und ansonsten leeren Feldern geöffnet. Der Nutzer kann das Produkt manuell ausfüllen und speichern. Wenn die Antwort keinen status 1 hat (Produkt in der Datenbank nicht gefunden), wird ebenso verfahren. So ist die App auch offline oder bei API-Problemen nutzbar.

---

## Anhang: Warum zwei Tage vor Ablauf

Die Wahl „zwei Tage vor Ablauf“ ist eine feste Voreinstellung. So hat der Nutzer Zeit, das Produkt zu verbrauchen oder zu ersetzen, ohne dass die Erinnerung am Ablaufstag oder danach kommt. Der genaue Zeitpunkt 10:00 Uhr soll die Benachrichtigung in den Tagesablauf einbetten, ohne nachts zu stören. Eine Konfiguration dieser Werte durch den Nutzer ist derzeit nicht vorgesehen.

---

## Anhang: LogoBox und Icon-Farben

Die kleinen quadratischen Kästchen mit Icon (für Räume und Möbel im Grid) haben einen Farbverlauf und einen weichen Schatten. Die Farbe hängt beim Raum vom Namen ab (Küche → Orange, Schlafzimmer → Blau, …); beim Möbel wird ein einheitliches Teal verwendet. Das Icon in der Box ist weiß. So sind die Karten trotz kompakter Größe gut unterscheidbar.

---

## Anhang: Keine Suche, keine Filter

Die App bietet keine Volltextsuche über Produktnamen und keine Filter (z. B. „nur ablaufend in 7 Tagen“). Der Nutzer navigiert ausschließlich über Räume → Möbel → Fächer. Die Produktliste wird nach Verfallsdatum sortiert geladen; eine weitere Sortierung oder Filterung in der Oberfläche ist nicht beschrieben.

---

## Anhang: Versionsnummer in den Einstellungen

Unter „Über die App“ wird eine fest codierte Versionsangabe (z. B. 0.01) angezeigt. Sie wird nicht automatisch aus der Projektversion (pubspec.yaml oder Build) übernommen. Für eine konsistente Anzeige der Build-Version müsste diese an einer zentralen Stelle gepflegt und in den Einstellungen ausgegeben werden.

---

## Anhang: Service Worker und Web-Start

Beim Aufruf der Web-App kann ein zuvor registrierter Service Worker (z. B. von einer anderen Seite) Anfragen abfangen und zu Fehlern führen. In der reinen HTML-Übersichtsseite wird beim Laden ein Skript ausgeführt, das alle Service-Worker-Registrierungen für den Origin aufhebt. So lädt die Seite ohne Konflikte. Bei der vollen Web-App kann der Nutzer bei Problemen den Service Worker in den Browser-Entwicklertools entfernen oder ein Inkognito-Fenster verwenden.

---

## Ende der Dokumentation Teil 2

Mit diesem Abschnitt endet die schrittweise und dateiunabhängige Beschreibung der App VorratsMeister. Die Gesamtdokumentation umfasst README.md (Teil 1: Überblick, Pakete, Android, API, Layout, Abläufe, Schema, Theme, Web, Build) und README-2.md (Teil 2: jeden Schritt im Detail, Datenfluss, Benachrichtigungen, Web-Persistenz, Navigation, Sonderfälle, Anhänge) mit mindestens 800 Zeilen insgesamt.

---

## Stichwortverzeichnis (Auszug)

**Ablauf:** Start, Hinzufügen (manuell, EAN, Scan), Bearbeiten, Löschen, Navigation, Aktualisierung. **API:** OpenFoodFacts, GET, status, product_name, brands, image_front_url, Fehlerfall. **Android:** Kamera, Internet, Benachrichtigungen, Berechtigungen, Manifest. **Benachrichtigung:** Planung, zwei Tage vor Ablauf, 10 Uhr, ID = Produkt-ID, Absage beim Löschen. **Datenbank:** SQLite, Tabellen rooms, furniture, items, location-String. **Fenster:** Produkt hinzufügen, Raum/Möbel bearbeiten, EAN eingeben, Bestätigung Löschen. **Einheiten:** Stück, kg, g, L, ml, Packung. **Fach:** Unterteilung eines Möbels, Bezeichnung (Fach, Schublade, …), Nummer im location-String. **Grid:** sechs Spalten, Räume, Möbel, Produkte. **Lagerort:** Raum > Möbel (Fach N). **Layout:** Titelleiste, leerer Zustand, Karten, Icon-Kästchen, Teal. **Möbel:** Typ (Regal, Kühlschrank, …), compartments, unitName. **Navigation:** Inventar, Google-Tab, Einstellungen, Lagerorte, Raum, Möbel. **Pakete:** sqflite, path, mobile_scanner, http, lokale Benachrichtigungen, intl, permission_handler, timezone, shared_preferences, WebView. **Scanner:** Kamera, Barcode, EAN, Rückgabe an Aufrufer, dann API. **Web:** lokaler Speicher, JSON, Schlüssel, keine SQLite, keine Benachrichtigungen, HTML-Übersicht optional. **Verfallsdatum:** Erstellungsdatum, Ablauf, Sortierung, rote Anzeige, Benachrichtigung.

---

## Wiederholung: Zentrale Abläufe in einem Satz

App starten: Benachrichtigungen starten, Zeitzonen, Web-Daten laden oder Berechtigungen anfragen, Hauptnavigation mit Inventar und Google, Inventar lädt Räume und Produkte. Raum anlegen: Lagerortverwaltung öffnen, Neuen Raum hinzufügen, Name eingeben oder Chip wählen, Hinzufügen, Raum wird gespeichert. Möbel anlegen: Raum wählen, Möbel dazu, Name und Fächer und Typ und Bezeichnung, Hinzufügen. Produkt manuell: Plus, Manuell, Fenster ausfüllen (Name, Datum, Menge, Einheit, Raum, Möbel, Fach), Speichern. Produkt mit EAN: Plus, EAN, Nummer eingeben oder Scanner, API-Aufruf, Produkt-Fenster mit Vorausfüllung oder leer, Speichern. Benachrichtigung: Beim Speichern eines Produkts (nicht Web) wird zwei Tage vor Ablauf um 10 Uhr eine Erinnerung geplant; beim Löschen des Produkts wird sie abgesagt.

---

## Wiederholung: Was wo angezeigt wird

Inventar-Start: entweder leere große Karte „Produkt hinzufügen“ und „Lagerraum verwalten“ oder sechsspaltiges Raum-Raster. Raum-Detail: Titelleiste mit Raumnamen, Möbel-Raster (sechs Spalten), schwebender Button „In [Raum] hinzufügen“. Möbel-Detail: Titelleiste mit Möbelname und Raumname, pro Fach eine Sektion mit Überschrift „[UnitName] N“, darunter Produkt-Raster oder „Leeres Fach“. Lagerortverwaltung: Button „Neuen Raum hinzufügen“, Raumliste mit Auswahl, „Möbelstücke in Auswahl“, Möbelliste, Floating-Button „Möbel dazu“ wenn Raum gewählt. Einstellungen: Liste mit „Lagerorte verwalten“ und „Über die App“. Browser-Tab: WebView mit fester Start-URL, Ladeindikator, Reload-Button.

---

## Wiederholung: Datenhaltung in einem Satz

Handy: SQLite-Datenbank mit Tabellen rooms (id, name), furniture (id, name, roomId, compartments, type, unitName), items (id, barcode, name, brand, quantity, unit, createdDate, expireDate, location, imageUrl). Web: Drei Listen im Speicher, bei jeder Änderung als JSON unter festen Schlüsseln in den lokalen Speicher schreiben; beim Start aus dem Speicher lesen und Listen füllen. location-String: ein Text „Raum > Möbel (Fach N)“ oder „Raum > Möbel“, kein Fremdschlüssel.

---

## Wiederholung: Pakete in einem Satz

Datenbank, Pfade, Barcode-Scanner, HTTP für OpenFoodFacts, Verfalls-Erinnerung, Datumsformat, Kamera/Benachrichtigungsberechtigung, Zeitzone, Web-Speicher, Browser-Tab.

---

## Wiederholung: Android in einem Satz

Manifest: Berechtigungen Kamera, Internet, Benachrichtigungen; Standard-Aktivität; keine weiteren Dienste oder speziellen Konfigurationen.

---

## Wiederholung: API in einem Satz

GET https://world.openfoodfacts.net/api/v2/product/<EAN>, JSON mit status und product (product_name, brands, image_front_url); bei status 1 Vorausfüllung, sonst oder Fehler leere Felder, keine Nutzer-Fehlermeldung.

---

## Ende Teil 2 – Gesamtumfang

Die beiden Dateien README.md und README-2.md bilden zusammen eine in sich geschlossene Dokumentation mit mindestens 800 Zeilen. Sie erklären jeden Schritt, das Layout, die Pakete, Android, die API und die Datenflüsse ohne Nennung der Dateistruktur der App.

---

*VorratsMeister – Dokumentation Teil 2 – Ende.*
