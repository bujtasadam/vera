# Javaslatok a VERA továbbfejlesztésére (legacy mód megtartásával)

Készítette: Kis Zöld Barát, 2026-12-21. Pilot tapasztalat alapján: weboldal karbantartás, szintaxishiba némán törte a belépést.

## 1. Pre-push ellenőrző hookok (opcionális, legacy érintetlen)
- Konfigurálható ellenőrzések push előtt: szintaxis (node --check, python -m py_compile), JSON érvényesség, fedőnév/szűrő script futtatása.
- Ha ellenőrzés hibát ad, push megáll, beszédes hibaüzenettel.
- Legacy mód: hookok nélkül minden a régi módon működik.

## 2. Verzió beírása a felületbe
- Konfigurálható helyettesítés: verziószám beírása megadott fájlokba (pl. index.html lábjegyzet), hogy a futó verzió látszódjon.
- Legacy: kikapcsolva nincs változás.

## 3. Száraz futás (dry-run)
- --dry-run kapcsoló headless módban: megmutatja mit tenne, nem ír, nem pushol.
- Tokenbarát kimenet ai nyelvvel.

## 4. Állapot lekérdezés
- --action status: utolsó verzió, módosított fájlok, következő lépés, egy sorban.
- Segít agentnek és embernek egyaránt.

## 5. Visszagörgetés
- --action rollback --version vX.Y.Z: előző verzió visszaállítása tag alapján, új commitként, történelem megtartásával.

Minden javaslat opcionális kapcsolóval, alapértelmezésben kikapcsolva, legacy mód változatlan.
