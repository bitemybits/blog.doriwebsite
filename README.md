# Le guide di Dori CAF

Blog bilingue italiano e romeno per lo studio di Moncalieri. Indirizzo pubblico previsto: https://blog.doricaf.com/

## Sviluppo e pubblicazione

- Eseguire `python3 build.py` con Python 3.11 o successivo. Non servono pacchetti aggiuntivi.
- Per controllare il sito in locale, eseguire `python3 -m http.server 8000 --directory dist` e aprire http://localhost:8000/.
- Su Cloudflare Pages usare il ramo `main`, il comando `python3 build.py` e la cartella di destinazione `dist`.

## Aggiornare una guida

I file JSON in `content/` contengono le due versioni dello stesso articolo. Mantenere gli indirizzi già pubblicati, controllare le fonti istituzionali e aggiornare entrambe le lingue insieme. Verificare periodicamente le indicazioni fiscali e amministrative e aggiornare la data di revisione solo dopo un controllo effettivo.

Le immagini delle guide sono illustrazioni generate con IA. Non raffigurano i clienti del CAF. I collegamenti ai contatti e all’appuntamento rimandano ai canali ufficiali dello studio.
