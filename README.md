# Scraping di una libreria online

Script di **web scraping** che raccoglie dati strutturati dal catalogo di una
libreria online e li salva in CSV, pronti per l'analisi di mercato.

Progetto del Master in Data Engineering di ProfessionAI (corso di Web Scraping).

## Contesto

*BookSmart Solutions S.r.l.* è un'azienda di vendita di libri online che vuole
migliorare le proprie analisi di mercato e comprendere meglio la concorrenza,
raccogliendo dati strutturati dalle pagine di una libreria online concorrente.
Per farlo serve uno script che estragga in automatico le informazioni chiave dei
libri presenti sul sito.

## Obiettivo

Estrarre, per ogni libro del catalogo, le seguenti informazioni e salvarle in un
file CSV strutturato:

| Campo | Descrizione |
|---|---|
| **Titolo** | Nome del libro |
| **Valutazione in stelle** | Rating convertito in valore numerico da 1 a 5 |
| **Prezzo** | Prezzo del libro |
| **Disponibilità** | Se il libro è in stock o esaurito |

## Sito target

Lo scraping viene eseguito su **[books.toscrape.com](https://books.toscrape.com)**,
un sito-sandbox creato appositamente per esercitarsi con il web scraping (quindi
senza alcun problema di natura legale o di policy).

## Output

I dati vengono salvati in **`books.csv`**, con una riga per libro e le colonne
`titolo`, `valutazione_in_stelle`, `prezzo`, `disponibilita`. Il file è
direttamente utilizzabile da strumenti di analisi (Excel, Power BI, Tableau) o
per ulteriori elaborazioni.

## Come funziona

Lo script è organizzato come **pipeline funzionale**: l'HTML di ogni pagina del
catalogo viene prodotto da un generatore e fatto scorrere attraverso una catena
di funzioni di estrazione, trasformazione e salvataggio.

1. **Navigazione** (`scraper.py`) — con **Selenium** (Chrome headless) si apre il
   catalogo e si scorrono le pagine seguendo il pulsante *next*, raccogliendo
   l'HTML di ognuna.
2. **Parsing** (`parsing.py`) — con **BeautifulSoup** si individuano i blocchi
   `product_pod` e si estraggono titolo, rating, prezzo e disponibilità.
3. **Strutturazione e salvataggio** (`storage.py`) — i record vengono organizzati
   in un DataFrame **pandas** e accodati al CSV pagina per pagina.

La robustezza richiesta dalla consegna è gestita con:

- **retry** con backoff esponenziale (`tenacity`) sugli errori di rete/timeout;
- **rate limiting** (`ratelimit`) per non sovraccaricare il sito;
- **gestione dei dati mancanti**, così che l'assenza di un campo non interrompa
  l'esecuzione;
- **logging in formato JSON** (compatibile con stack tipo ELK/Kibana) per il
  monitoraggio dell'esecuzione.

## Struttura del repository

```
bookscraper/
├── __init__.py
├── __main__.py     # abilita `python -m bookscraper`
├── config.py       # costanti e configurazione del logging
├── parsing.py      # estrazione dei dati dall'HTML (BeautifulSoup)
├── scraper.py      # navigazione e raccolta HTML (Selenium)
├── storage.py      # strutturazione e salvataggio su CSV (pandas)
└── pipeline.py     # orchestrazione della pipeline + entry-point
requirements.txt
README.md
```

Importare un singolo modulo non ha side-effect: il logging viene configurato solo
all'avvio della pipeline, non all'import, e le funzioni di parsing dipendono solo
da BeautifulSoup (utile per testarle in isolamento).

## Esecuzione

Requisiti: **Python 3.11+** e **Google Chrome** installato (il ChromeDriver
corrispondente è gestito automaticamente da Selenium Manager).

```bash
# 1. Installa le dipendenze (preferibilmente in un virtualenv)
pip install -r requirements.txt

# 2. Avvia la pipeline
python -m bookscraper
```

Al termine viene generato `books.csv` nella cartella corrente, con una riga per
ciascun libro del catalogo.
