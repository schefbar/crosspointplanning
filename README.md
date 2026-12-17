# KerkPlanner

## Publiceren op GitHub Pages
1. Maak op GitHub een **openbare** repository met naam `kerkplanner`.
2. Upload **alle bestanden en mappen** uit dit pakket naar de hoofdmap van de repository, inclusief `.github/workflows/update-planning.yml` en `scripts/update_planning.py`. Let op: `.github` is een verborgen map.
3. Ga naar **Settings → Actions → General → Workflow permissions** en kies **Read and write permissions** als dit beschikbaar is. De workflow vraagt zelf ook `contents: write`.
4. Ga naar **Actions → Kerkplanning verversen → Run workflow**. Controleer dat deze groen wordt en `planning.json` gevuld raakt. Als dit mislukt, lees de fout in de workflow; de CSV-structuur of bereikbaarheid kan afwijken.
5. Ga naar **Settings → Pages → Build and deployment**. Kies **Deploy from a branch**, branch **main**, map **/(root)** en sla op.
6. Open `https://GEBRUIKERSNAAM.github.io/kerkplanner/` (vervang GEBRUIKERSNAAM door je eigen GitHub-gebruikersnaam).

De workflow draait daarna ongeveer ieder uur; GitHub kan geplande taken vertragen. De pagina leest bij openen de laatst gepubliceerde `planning.json` in. De eerste versie bevat ook voorbeeldgegevens uit een screenshot als de JSON nog leeg is.

## Let op
- Deze website en `planning.json` zijn openbaar. Vraag vooraf toestemming voor het openbaar delen van namen en roosters.
- De eerste screenshot bevat geen diensttijden. Agenda-items zijn daarom **hele-dag-afspraken**; pas dit aan wanneer tijden bekend zijn.
- De originele Google Sheet wordt nooit gewijzigd.
- Voor een nieuwe versie controleer je of de kolommen in de gepubliceerde CSV nog hetzelfde zijn.

Automatische planning gecontroleerd.
