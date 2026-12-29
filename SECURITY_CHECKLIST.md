# ConsultTrack: Sicherheits- und Release-Checkliste

**Ausgangsstand:** 0.6.0-dev.17 (Entwicklungsnummer ggf. aktualisieren)  
**Ziel:** Sichere, dokumentierte Version 1.0.0  
**Vorgehen:** Änderungen zuerst unter Windows testen, dann Backup und NAS-Deployment. Bei jedem testbaren Stand `app/version.py` hochzählen.

## Bereits erledigt

- [x] Passwort-Hashes, Login und Logout
- [x] Rollenbasierter Administratorzugriff und Benutzerverwaltung
- [x] Passwortänderung und administratives Zurücksetzen
- [x] CSRF-Schutz für POST-Formulare
- [x] Geschützte Beratungs- und Export-Routen
- [x] Deaktivierte Benutzer verlieren bestehende Sitzungsberechtigungen (manuell getestet)
- [x] Waitress auf dem NAS
- [x] SQLite-Backups mit Integritätsprüfung und Aufbewahrung
- [x] Backup-Kopie separat geöffnet und 96 Beratungen / 1 Berater geprüft

## 1. SECRET_KEY absichern (kritisch)

### Umsetzung

1. In `config.py` den unsicheren Fallback entfernen:

   ```python
   import os

   SECRET_KEY = os.environ.get("CONSULTTRACK_SECRET_KEY")
   if not SECRET_KEY:
       raise RuntimeError("CONSULTTRACK_SECRET_KEY is required")
   ```

2. Für **jede Installation** einmal einen eigenen Schlüssel erzeugen:

   ```powershell
   .\venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
   ```

3. Unter Windows für den aktuellen PowerShell-Prozess setzen (Wert nicht ins Git einchecken):

   ```powershell
   $env:CONSULTTRACK_SECRET_KEY = "HIER_DEN_EIGENEN_SCHLUESSEL_EINSETZEN"
   python run.py
   ```

4. Auf der Synology eine nur für den ausführenden Benutzer zugängliche Konfigurationsdatei **außerhalb des Repositories** erstellen, z. B. `/volume1/consulttrack-config/consulttrack.env`:

   ```sh
   CONSULTTRACK_SECRET_KEY='HIER_DEN_NAS_SCHLUESSEL_EINSETZEN'
   ```

5. In `start_consulttrack.sh` **vor** dem Python-Aufruf laden:

   ```sh
   set -a
   . /volume1/consulttrack-config/consulttrack.env
   set +a
   ```

6. Datei- und Synology-ACL-Rechte auf `settstep` und berechtigte Administratoren beschränken. Niemals ins Repository oder Deployment-Paket kopieren. Bei weiteren CLI-Skripten (`create_user.py`, `backup_consulttrack.py`, Migrationen) muss dieselbe Umgebungsvariable verfügbar sein, wenn diese `create_app()` aufrufen.

### Test

- [x] Mit Schlüssel startet ConsultTrack, Login und CSRF funktionieren.
- [x] Ohne Schlüssel bricht der Start mit verständlichem Fehler ab.
- [x] Windows und NAS verwenden unterschiedliche, stabile Schlüssel.
- [x] Keine Schlüssel in Git, Logs oder Screenshots.
- [x] Nach Schlüsselwechsel erneute Anmeldung erfolgreich (alte Sessions werden ungültig).

**Commit:** `security: require secret key from environment`

## 2. Session-Cookies härten

In `config.py` ergänzen:

```python
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_SECURE = os.getenv("CONSULTTRACK_COOKIE_SECURE", "false").lower() == "true"
```

Bei HTTPS `CONSULTTRACK_COOKIE_SECURE=true` setzen. **Nicht** auf der bisherigen HTTP-Adresse aktivieren, sonst wird das Cookie dort nicht gesendet. Auch Flask-Login-Remember-Cookies prüfen, falls diese Funktion später verwendet wird.

### Test

- [ ] Login, Spracheinstellung und Logout funktionieren unter Windows und NAS.
- [ ] In Edge-Entwicklertools unter Application/Storage → Cookies: `HttpOnly`, `SameSite`, `Secure` prüfen.
- [ ] HTTPS-Installation setzt `Secure`.

**Commit:** `security: harden session cookie settings`

## 3. Login-Versuche begrenzen

1. Im Windows-venv `python -m pip install Flask-Limiter`; `Flask-Limiter` in `requirements.txt` aufnehmen.
2. In `app/extensions.py`:

   ```python
   from flask_limiter import Limiter
   from flask_limiter.util import get_remote_address
   limiter = Limiter(key_func=get_remote_address, default_limits=[])
   ```

3. In `create_app()` nach Import von `limiter`: `limiter.init_app(app)`.
4. In `app/routes/auth.py` `limiter` importieren und über `login()` ergänzen:

   ```python
   @auth_bp.route("/login", methods=["GET", "POST"])
   @limiter.limit("5 per minute", methods=["POST"])
   def login():
       ...
   ```

5. Für den produktiven Betrieb ein geeignetes gemeinsames/persistentes Storage-Backend konfigurieren. Der In-Memory-Speicher ist laut Flask-Limiter nur für Entwicklung/Tests gedacht. Vor einem Reverse Proxy die korrekte, vertrauenswürdig ermittelte Client-IP sicherstellen; nicht beliebige Forwarded-Header akzeptieren. HTTP 429 benutzerfreundlich und zweisprachig behandeln.

### Test

- [ ] Wiederholte Fehlversuche führen zu HTTP 429.
- [ ] Nach Ablauf des Limits funktioniert die Anmeldung wieder.
- [ ] Normale Navigation bleibt möglich.
- [ ] Verhalten auf dem NAS nach Neustart und bei mehreren Clients geprüft.

**Commit:** `security: limit repeated login attempts`

## 4. HTTPS und Netzwerkzugriff

- [ ] Keine Router-Portweiterleitung direkt auf Waitress-Port 8087.
- [ ] Für Zugriff über unsichere Netze HTTPS über einen korrekt konfigurierten Reverse Proxy verwenden.
- [ ] Gültiges Zertifikat und sichere Cookie-Einstellung prüfen.
- [ ] Waitress nur über vertrauenswürdige interne Schnittstelle erreichbar machen; Proxy-Header nur vom eigenen Proxy akzeptieren.
- [ ] Bei reinem LAN-Betrieb Zugriff per Firewall auf vertrauenswürdige Geräte beschränken.
- [ ] Login, Export, CSRF und Sprachwechsel über die endgültige Adresse testen.

**Commit bei Dokumentationsänderungen:** `docs: document secure HTTPS deployment`

## 5. HTTP-Sicherheitsheader

In `create_app()` registrieren:

```python
@app.after_request
def add_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response
```

- [ ] In Edge F12 → Network → Response Headers prüfen.
- [ ] Login, Formulare, Buttons und Excel-Export funktionieren.
- [ ] Content Security Policy separat planen: Bootstrap-CDN und Inline-JavaScript zunächst inventarisieren.
- [ ] HSTS erst nach funktionierender HTTPS-Konfiguration erwägen.

**Commit:** `security: add HTTP security headers`

## 6. Automatisierte Sicherheitstests

1. `python -m pip install pytest`; Entwicklungsabhängigkeit dokumentieren.
2. Flask-Testkonfiguration einführen, bevor `db.init_app()` läuft. **Nie** produktive Datenbank für Tests verwenden.
3. `tests/conftest.py` für isolierte Test-App, SQLite-Testdatenbank und Testbenutzer anlegen.
4. Testmodule ergänzen: `test_auth.py`, `test_authorization.py`, `test_csrf.py`, `test_users.py`.
5. Ausführen:

   ```powershell
   python -m pytest -v
   ```

### Testfälle

- [ ] Richtiges/falsches Passwort; Logout.
- [ ] Deaktivierter Benutzer: Login und bestehende Session gesperrt.
- [ ] Anonym: keine Beratungen, kein Export.
- [ ] Normaler Benutzer: keine Admin-Routen oder Admin-POSTs.
- [ ] CSRF-Token fehlt: POST wird abgelehnt.
- [ ] Selbstlöschung/-deaktivierung und letzter aktiver Admin geschützt.
- [ ] Passwortänderung und Admin-Reset funktionieren.
- [ ] CRUD, Filter und Excel-Export mit Testdaten.

**Commit:** `test: cover authentication authorization and CSRF`

## 7. NAS-Datenbank- und Backup-Berechtigungen

Prüfen:

```sh
ls -l /volume1/projects/consulttrack/consulttrack.db
synoacltool -get /volume1/consulttrack-backups-secure
```

- [ ] Nur berechtigte Benutzer dürfen Datenbank und Backups lesen.
- [ ] `settstep` darf Backup erstellen und Aufbewahrung ausführen.
- [ ] Synology-ACLs in DSM prüfen; keine pauschalen rekursiven `chmod`-Änderungen am `projects`-Ordner.
- [ ] Datenbank, `.env`, Logs und Backups werden nicht durch Deployment überschrieben oder öffentlich ausgeliefert.
- [ ] Mindestens eine regelmäßige Sicherung auf ein **anderes Gerät** einrichten.
- [ ] Wiederherstellung erneut aus einem externen Backup testen.

**Commit nur für Dokumentation:** `docs: document database and backup permissions`

## 8. Repository und Abhängigkeiten prüfen

- [ ] Projektweit nach `SECRET_KEY`, `password`, `token`, `DEBUG` und hartkodierten Pfaden suchen.
- [ ] `.gitignore` enthält `venv/`, `__pycache__/`, `*.pyc`, `.env`, `.env.*`, `*.db`, `*.sqlite*`, `*.log`, `*.pid`, `TODO/`.
- [ ] `git ls-files` prüfen: keine Datenbanken, Backups oder echten Geheimnisse versioniert.
- [ ] `python -m pip list --outdated` prüfen; Updates gezielt testen.
- [ ] Abhängigkeitsscan durchführen und Findings bewerten.
- [ ] `DEBUG=False` im NAS; kein Flask-Debugger öffentlich erreichbar.

**Commit:** `chore: complete pre-release security review`

## 9. README und Installation

Vorgeschlagene Struktur:

```text
README.md
docs/installation-windows.md
docs/installation-linux.md
docs/installation-synology.md
docs/configuration.md
docs/backup-restore.md
docs/security.md
docs/troubleshooting.md
```

- [ ] Zweck, Screenshots, Funktionen, unterstützte Sprachen und Lizenz.
- [ ] Voraussetzungen, venv, `pip install -r requirements.txt`.
- [ ] Konfiguration einschließlich `CONSULTTRACK_SECRET_KEY` und Backup-Verzeichnis.
- [ ] Migrationen mit `flask db upgrade`.
- [ ] Ersten Admin ohne Standardpasswort über `create_user.py` und `promote_user.py` anlegen.
- [ ] Waitress-Start, Synology-Aufgabenplaner und Stop-Skript.
- [ ] Backup, Aufbewahrung und Wiederherstellung.
- [ ] Upgrade-Anleitung ohne Überschreiben der SQLite-Datenbank.
- [ ] Bekannte Einschränkungen und Roadmap: CSV, Exportvorlagen, Statistik.
- [ ] Frische Installation auf leerer Testumgebung erfolgreich.

**Commit:** `docs: add installation administration and recovery guides`

## 10. Version 1.0.0 veröffentlichen

- [ ] Alle kritischen Sicherheitsprüfungen erfolgreich.
- [ ] Testinstallation und Backup-Wiederherstellung erfolgreich.
- [ ] Dokumentation vollständig; keine Geheimnisse im Repository.
- [ ] `VERSION = "1.0.0"` setzen und committen.
- [ ] Annotierten Git-Tag `v1.0.0` erstellen und pushen.
- [ ] GitHub-Release mit Release Notes veröffentlichen.

**Release-Commit:** `chore: release version 1.0.0`  
**Release-Titel:** `ConsultTrack v1.0.0 - First Stable Release`

## Quellen

- Flask-Konfiguration und SECRET_KEY: https://flask.palletsprojects.com/en/stable/config/
- Flask-Limiter: https://flask-limiter.readthedocs.io/en/stable/
- Flask-Sicherheit: https://flask.palletsprojects.com/en/stable/web-security/
