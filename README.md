# Scraping di una libreria online

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/profession-ai-data-engineering-master/profession_ai_data_engineering_progetto5/blob/main/profession_ai_data_engineering_progetto5.ipynb)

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

Lo script è impostato come **pipeline funzionale**: l'HTML di ogni pagina del
catalogo viene prodotto da un generatore e fatto scorrere attraverso una catena
di funzioni di estrazione, trasformazione e salvataggio.

1. **Navigazione** — con **Selenium** (Chrome headless) si apre il catalogo e si
   scorrono le pagine seguendo il pulsante *next*, raccogliendo l'HTML di ognuna.
2. **Parsing** — con **BeautifulSoup** si individuano i blocchi `product_pod` e
   si estraggono titolo, rating, prezzo e disponibilità di ciascun libro.
3. **Strutturazione e salvataggio** — i record vengono organizzati in un
   DataFrame **pandas** e accodati al CSV pagina per pagina.

La robustezza richiesta dalla consegna è gestita con:

- **retry** con backoff esponenziale (`tenacity`) sugli errori di rete/timeout;
- **rate limiting** (`ratelimit`) per non sovraccaricare il sito;
- **gestione dei dati mancanti**, così che l'assenza di un campo non interrompa
  l'esecuzione;
- **logging in formato JSON** (compatibile con stack tipo ELK/Kibana) per il
  monitoraggio dell'esecuzione.

## Struttura del repository

| File | Descrizione |
|---|---|
| `profession_ai_data_engineering_progetto5.ipynb` | Notebook originale, eseguibile su Google Colab |
| `profession_ai_data_engineering_progetto5.py` | Stesso contenuto in formato [jupytext](https://jupytext.readthedocs.io) *percent*, versionabile e diffabile |
| `README.md` | Questo documento |

> I due file contengono lo stesso codice: il `.ipynb` è comodo da eseguire, il
> `.py` da leggere e versionare. La consegna originale completa è conservata
> intatta come blocco introduttivo all'interno dello script.

## Esecuzione

Il modo più semplice è **Google Colab**: apri il notebook con il badge in cima
a questo README ed esegui le celle in ordine. La prima cella installa Chrome e
ChromeDriver nell'ambiente Colab; al termine viene generato `books.csv`.

Per l'esecuzione in locale servono Chrome/ChromeDriver e le dipendenze Python:

```
selenium
chromedriver-autoinstaller
beautifulsoup4
pandas
tenacity
ratelimit
python-json-logger
```
