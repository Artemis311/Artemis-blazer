# TCP-Standard im Kernel für das Pixel 10 Pro

Der Build verwendet das unveränderte BBRv1 aus dem [GrapheneOS-Kernel
6.18](https://github.com/GrapheneOS/kernel_common-6.18/blob/2938dcca8d10a2af70d0739f83412a202ffdaabb/net/ipv4/tcp_bbr.c).
Der TCP-Schritt prüft den Git-Hash dieser Datei und die SHA-256-Prüfsumme der
arm64-Konfiguration. Er ergänzt ausschließlich `CONFIG_DEFAULT_BBR=y`.
CUBIC bleibt auswählbar. Die Paketwarteschlange bleibt unverändert.

Der Image-Test liest die eingebettete Konfiguration und erwartet
`CONFIG_TCP_CONG_BBR=y`, `CONFIG_DEFAULT_BBR=y` und `CONFIG_DEFAULT_TCP_CONG="bbr"`.
Android kann den Wert später überschreiben. Nach einer Installation lässt sich
der aktive Algorithmus mit `adb shell cat /proc/sys/net/ipv4/tcp_congestion_control`
prüfen. Die Ausgabe `bbr` allein belegt keine Versionsnummer.
