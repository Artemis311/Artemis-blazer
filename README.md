# Artemis Blazer

**Entwicklungsstand für das Pixel 10 Pro (blazer).** Der Kernel wurde auf GitHub kompiliert.
Es gibt noch kein signiertes, auf einem Gerät getestetes Installationspaket.
Die ursprünglichen Anleitungen von mgiganto stehen in UPSTREAM.md und BUILD.md.
Die dort genannten fremden Update-URLs sind keine Artemis-Feeds.

## Prüfergebnis für 2026120600

Der [Quelltest](https://github.com/Artemis311/Artemis-blazer/actions/runs/49373029279)
und der [Kleaf-Build](https://github.com/Artemis311/Artemis-blazer/actions/runs/49373350274)
waren erfolgreich. Der Build lief auf Commit `07dceae5c7cc66107a1c8aac765691f864f38444`.
Er prüfte die Kennung `v3.0.0-artemis-always` (35157), den Paketnamen und den
Zertifikatsfingerabdruck von SukiSU Nova im Image. Die Liste enthält das Image und
406 Kernelmodule. Der Job speichert nur die Prüfsummen für sieben Tage.

SHA-256 des Kernel-Images aus diesem Lauf

```text
7b720502a3c054fcebb44e9bb406e4be6b4fc5c33e3d2f1bdc54aaeb00b724e5
```

Der Lauf enthält keinen Gerätetest. Das Aktivieren von Root ohne Lauter-Taste
muss noch bei einem echten Neustart geprüft werden. Für die spätere OS-Integration
ist ein neuer Build mit gesicherten, zusammengehörigen Kernel- und Moduldateien nötig.

## Startmodus

Die Build-Variante `always` aktiviert KernelSU beim Start ohne Tastendruck.
Apps brauchen weiterhin eine Freigabe im Manager. Ein Neustart ohne Lauter-Taste
bietet damit keinen rootfreien Betrieb mehr. Für `on-demand` bleibt das bisherige
Verhalten erhalten. Ein Wechsel erfolgt über eine eigene vollständige, neuere
Systemversion mit passenden Signaturen. Custota schaltet keine Kerneloption zur
Laufzeit um.

## Quellen prüfen

- [msg-GrapheneOS](https://github.com/mgiganto/msg-GrapheneOS/tree/15331273f25c186e5f7fef12af10f680c253eca8)
- [Kernel-Patch für 2026120600](https://github.com/mgiganto/grapheneos_kernel_patch/tree/6799b2022a1086a6d45cdf06ca073018ef03157a)
- [GrapheneOS Build](https://grapheneos.org/build#kernel-compilation)

`python3 -B artemis/test_overlay.py` prüft die Quellprüfsumme, verwirft ungültige
Modi und wendet beide Varianten in temporären Git-Indizes auf die originalen
Kconfig- und Makefile-Dateien an. Nur die Startvariable und die Build-Kennung
unterscheiden sich. Die Versionsbestimmung im Kbuild läuft ohne externe API.
Die bestehende Prüfung der Manager-Signatur bleibt erhalten.

## Linux-Build

Für einen vorbereiteten Linux-Buildrechner mit Git, Python 3, Android repo und
den GrapheneOS-Buildabhängigkeiten wird das Skript aus dem Projektstamm gestartet.

```bash
bash artemis/build-kernel.sh always /var/tmp/artemis-blazer-always
```

Der zweite Parameter muss ein neuer Pfad sein. Das Skript bezieht den Kernel-Tag
2026120600, kontrolliert die Revisionen und startet den Kleaf-Build für muzel.
Die Ausgabe ist ein Kernel mit Modulen. Integration in den OS-Build, Apps Scopes,
Custota, die vollständige Paketierung sowie der Gerätetest sind noch offen.
Die Kernel-Konfiguration verlangt signierte Module. Keinesfalls nur das Boot-Image
des vorhandenen Systems austauschen. Der Versionsstand ist fest gepinnt und
muss vor einer Veröffentlichung gegen aktuelle Sicherheitsupdates geprüft werden.

## Signierung und Custota

Der manuelle [Signierworkflow](https://github.com/Artemis311/ota/actions/workflows/artemis-blazer-sign.yml)
liegt im bestehenden Projekt. Eine Referenzkopie steht unter artemis/sign-blazer.yml.
Kein Schlüssel wird in diesen Fork übernommen. Der Workflow ist auf Artemis311
und main beschränkt. Eingaben sind der Release-Tag in Artemis311/Artemis-blazer
und die unabhängig ermittelte SHA-256-Prüfsumme der geprüften vollständigen
blazer-full.zip. Das Paket muss bereits die richtige Kernelvariante, die zugehörigen
Module und Custota enthalten. Die Prüfung der Signatur eines Eingabepakets
ersetzt keine Prüfung seiner Herkunft. Die Option --rootless von avbroot überspringt
zusätzliche Root-Patches beim Neusignieren des bereits gebauten Systems.

Erst nach erfolgreicher AVB- und OTA-Prüfung erzeugt der Workflow ein zeitlich
befristetes Artefakt mit blazer.zip, blazer.zip.csig, blazer.json, öffentlichem
Schlüssel, Zertifikat und Prüfsummen. Das Artefakt ist kein aktiver Update-Server.
Ein stabiler HTTPS-Speicherort ist für den Livebetrieb erforderlich. Dort müssen
die drei Feed-Dateien zusammen liegen. Die JSON-Datei wird zuletzt aktualisiert.
Für künftige Updates sind neue Build-Fingerabdrücke und höhere Versionsstände nötig.

**Erstwechsel** Das Pixel verwendet den öffentlichen AVB-Schlüssel von mgiganto
(3584926a…acdf65d2). Der Workflow verlangt den Schlüssel aus Artemis311/ota
(3e7e6a64…0d8cd01e). Ein normaler Wechsel über Custota scheidet damit aus.
Vor dem Entsperren sind ein geprüftes Backup, ein vollständiger Installationssatz
und eine erneute Freigabe der Datenlöschung nötig. Erst nach der Migration darf
der neue Updatekanal aktiviert werden.
