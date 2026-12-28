---
name: youtube-first-comment
description: Use after uploading or publishing any YouTube video or Short - posts the channel's first comment via the YouTube Data API.
---

# Erster Kommentar unter jedem Upload

Nach jedem YouTube-Upload (Video oder Short) ohne Nachfrage:

1. Kommentar nehmen, den der Nutzer vorgegeben hat (z. B. aus der Daten-Datei des Videos).
   Gibt es keinen, eine kurze Frage an die Zuschauer in der Sprache des Videos schreiben.
2. Posten: `python3 <Ordner dieses Skills>/first_comment.py VIDEO_ID "TEXT"`
3. Ergebnis mit Link melden. Anheften geht über die API nicht: den Nutzer darum bitten.

Ist das Video noch privat oder geplant, geht kein Kommentar. Dann nach der Veröffentlichung
posten (wenn möglich eine geplante Aufgabe dafür anlegen) und das sagen.
Das Skript postet nicht doppelt.

## Einmalige Einrichtung (macht der Nutzer)

1. console.cloud.google.com: Projekt anlegen, „YouTube Data API v3“ aktivieren.
2. OAuth-Zustimmungsbildschirm: „Extern“, Status „In Produktion“ (bei „Test“ läuft der Token nach 7 Tagen ab).
3. Anmeldedaten: OAuth-Client vom Typ „Webanwendung“, Weiterleitungs-URI
   `https://developers.google.com/oauthplayground`.
4. developers.google.com/oauthplayground: Zahnrad, „Use your own OAuth credentials“, Scope
   `https://www.googleapis.com/auth/youtube.force-ssl`, mit dem Kanal anmelden, Refresh-Token holen.
5. In den Einstellungen der Cloud-Umgebung als Variablen speichern (nie in den Chat oder ins Repo):
   `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`. Sie stehen dort im Klartext.
   Danach eine neue Sitzung starten.
