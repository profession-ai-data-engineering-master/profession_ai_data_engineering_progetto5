# Scraping di una libreria online

[![CI](https://github.com/profession-ai-data-engineering-master/profession_ai_data_engineering_progetto5/actions/workflows/ci.yml/badge.svg)](https://github.com/profession-ai-data-engineering-master/profession_ai_data_engineering_progetto5/actions/workflows/ci.yml)

Script di **web scraping** che raccoglie dati strutturati dal catalogo di una
libreria online e li salva in CSV, pronti per l'analisi di mercato.

Progetto del Master in Data Engineering di ProfessionAI (corso di Web Scraping).

## Consegna del corso

### Contesto del Progetto

BookSmart Solutions S.r.l. è un'azienda specializzata nella vendita online di libri. L'azienda desidera migliorare le sue analisi di mercato e comprendere meglio la concorrenza, raccogliendo dati strutturati dalle pagine di una libreria online concorrente.  
Per farlo, è necessario implementare **uno script di scraping** che estragga informazioni chiave dai libri presenti nel sito.

### Obiettivo del Progetto

L'obiettivo principale è realizzare uno **script di web scraping** che possa estrarre le seguenti informazioni dai libri presenti nella libreria online:

- **Titolo del libro**
- **Valutazione in stelle** (rating)
- **Prezzo del libro**
- **Disponibilità** (se in stock o esaurito)

Una volta estratti, i dati dovranno essere organizzati in un formato strutturato e salvati in un file CSV, così da poter essere utilizzati dal team di marketing e vendita per l'analisi delle informazioni.

### Valore Aggiunto

Il progetto fornisce diversi vantaggi per BookSmart Solutions:

1. **Analisi Competitiva Avanzata**  
   L'accesso ai dati sui prezzi, sulle valutazioni e sulla disponibilità consente all'azienda di confrontare le sue offerte con quelle della concorrenza, migliorando le strategie di pricing e marketing.
2. **Ottimizzazione dell'Offerta di Prodotti**  
   Grazie alle informazioni raccolte, il team potrà identificare rapidamente i titoli più venduti o più apprezzati dal pubblico, permettendo a BookSmart di focalizzarsi sui prodotti che hanno maggiori probabilità di successo.
3. **Automazione delle Ricerche di Mercato**  
   Lo scraping automatizza un processo che altrimenti richiederebbe risorse e tempo, rendendo più efficiente la raccolta di dati importanti.
4. **Integrazione con Sistemi Interni**  
   Il file CSV prodotto può essere integrato facilmente con altri sistemi aziendali, come piattaforme di business intelligence o strumenti di analisi dei dati.

### Fasi del Progetto

#### 1. Estrarre i Dati delle Pagine dei Libri

Lo script deve effettuare il scraping delle pagine del sito web della libreria online <https://books.toscrape.com> e raccogliere le seguenti informazioni per ogni libro:

- **Titolo**: Nome del libro
- **Valutazione in stelle**: Rappresentata graficamente nel sito, deve essere convertita in un valore numerico (ad es. da 1 a 5 stelle).
- **Prezzo**: Catturare il prezzo indicato.
- **Disponibilità**: Verificare se il libro è disponibile o esaurito.

#### 2. Strutturare i Dati

I dati raccolti verranno strutturati in un formato tabellare con le seguenti colonne:

- Titolo
- Valutazione in stelle
- Prezzo
- Disponibilità

#### 3. Salvataggio in CSV

I dati devono essere salvati in un file chiamato **`books.csv`**.  
Questo file sarà facilmente leggibile da strumenti di analisi come Excel, Tableau o Power BI, e potrà essere utilizzato anche per ulteriori elaborazioni automatiche.

#### 4. Gestione delle Eccezioni

Durante lo scraping, è fondamentale gestire le eccezioni per evitare che lo script si interrompa in caso di errori come:

- **Errori di rete**: in caso di timeout o mancanza connessione al sito, lo script deve ritentare l'accesso o saltare il libro problematico.
- **Modifiche nel layout della pagina**: se la struttura HTML della pagina cambia, lo script deve essere abbastanza flessibile da adattarsi e continuare a raccogliere i dati.
- **Dati mancanti**: lo script deve essere in grado di gestire l'assenza di alcuni campi (ad es. se un libro non ha recensioni) senza fermarsi.

### Conclusione

Questo progetto di scraping fornirà a BookSmart Solutions una base dati completa e aggiornata delle offerte concorrenti, dando un importante vantaggio competitivo nel settore dell'e-commerce di libri. Grazie a queste informazioni, l'azienda potrà ottimizzare le proprie strategie di marketing e vendita, migliorando l'efficacia complessiva delle sue operazioni.

---

## Come funziona

Lo script è organizzato come **pipeline funzionale**: l'HTML di ogni pagina del
catalogo viene prodotto da un generatore e fatto scorrere attraverso una catena
di funzioni di estrazione, trasformazione e salvataggio.

1. **Navigazione** (`scraper.py`) — con **requests** si scarica l'HTML di ogni
   pagina del catalogo e si segue il link *next* fino all'ultima. Il sito è
   statico, quindi non serve un browser.
2. **Parsing** (`parsing.py`) — con **BeautifulSoup** si individuano i blocchi
   `product_pod` e si estraggono titolo, rating, prezzo e disponibilità.
3. **Strutturazione e salvataggio** (`storage.py`) — i record vengono organizzati
   in un DataFrame **pandas** e accodati al CSV pagina per pagina.

La robustezza richiesta dalla consegna è gestita con:

- **retry** con backoff esponenziale (`tenacity`) sugli errori di rete/timeout;
- **rate limiting** (`ratelimit`) per non sovraccaricare il sito;
- **gestione dei dati mancanti**, così che l'assenza di un campo non interrompa
  l'esecuzione;
- **logging a console** (livello INFO, formato leggibile) per default; attivabile
  su file rotante JSON (compatibile ELK/Kibana) con `LOG_TO_FILE=1`.

## Struttura del repository

```
bookscraper/
├── __init__.py
├── __main__.py     # abilita `python -m bookscraper`
├── config.py       # costanti e configurazione del logging
├── parsing.py      # estrazione dei dati dall'HTML (BeautifulSoup)
├── scraper.py      # navigazione e raccolta HTML (requests)
├── storage.py      # strutturazione e salvataggio su CSV (pandas)
└── pipeline.py     # orchestrazione della pipeline + entry-point
tests/              # suite di test (pytest)
requirements.txt
requirements-dev.txt # dipendenze di sviluppo (pytest, coverage)
pyproject.toml      # configurazione di pytest e coverage
README.md
```

Importare un singolo modulo non ha side-effect: il logging viene configurato solo
all'avvio della pipeline, non all'import, e le funzioni di parsing dipendono solo
da BeautifulSoup (utile per testarle in isolamento).

## Esecuzione

Requisiti: **Python 3.11+**. Nessun browser necessario (il sito è statico).

```bash
# 1. Installa le dipendenze (preferibilmente in un virtualenv)
pip install -r requirements.txt

# 2. Avvia la pipeline
python -m bookscraper

# 2b. Con logging su file JSON (crea logs/app.log)
LOG_TO_FILE=1 python -m bookscraper
```

Al termine viene generato `books.csv` nella cartella corrente, con una riga per
ciascun libro del catalogo.

## Test

La suite usa **pytest** e non tocca la rete: il parsing è testato su frammenti
HTML che riproducono la struttura del sito, lo scraper con `requests` mockato e
la persistenza su file CSV temporanei.

```bash
# Installa le dipendenze di sviluppo (include quelle di runtime)
pip install -r requirements-dev.txt

# Esegui la suite con report di coverage
pytest
```
