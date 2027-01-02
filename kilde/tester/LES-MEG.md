# Tester for Drypp

Testene åpner appen i en nettleser på størrelse med en iPhone, trykker seg gjennom den og sjekker det som vises. De rører ikke appen på nettet eller data på noens telefon.

**Én gang:** installer Node, Python 3 og nettleseren testene bruker.

```bash
npm install --prefix kilde/tester
```

```bash
npx --prefix kilde/tester playwright install chromium
```

**Hver gang:** bygg appen, og kjør testene.

```bash
python3 kilde/build.py
```

```bash
node kilde/tester/kjor.js
```

Skriv nummer for å kjøre bare noen, for eksempel `node kilde/tester/kjor.js 38 39`. Med `--nett` kjøres også testen som henter bilder fra brenneriene.

## Godt å vite

- Testene 23 og 25–40 sjekker selv at svaret er riktig. Testene 03–19 skriver mest ut det de ser, og fanger først og fremst krasj og knapper som ikke virker. Les utskriften når du endrer noe de dekker.
- `tilpass.js` oversetter navn fra en eldre forside, slik at de eldste testene fortsatt virker. Nye tester bør bruke dagens navn direkte.
- `kaffe-prove.json` er en fast kopi av kaffelisten. Posene i `bilder/` er tegnet for testene.
- Endrer du noe med vilje, må testen som beskriver det gamle, endres også. Ikke slett en test bare for å bli kvitt en feil.
- Nye tester legges til som `41-navn.js` og så videre, hver med sin egen port.
- Dette erstatter ikke en prøve på en ekte iPhone.
