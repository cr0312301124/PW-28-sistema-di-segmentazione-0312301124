
# PW-28-sistema-di-segmentazione

Progetto di Machine Learning per la segmentazione automatica della clientela di un'azienda digitale di servizi, utilizzando l'algoritmo K-Means e un dataset di clienti simulati.

## Esecuzione online

È possibile utilizzare la dashboard online tramite il seguente link:

https://pw-28-sistema-di-segmentazione-0312301124.streamlit.app/

## Esecuzione in locale

Il progetto è stato sviluppato e testato utilizzando Python 3.14.10. È consigliato utilizzare la stessa versione per riprodurre i risultati presentati.

```bash
# Scarica il progetto tramite Git oppure dal browser (Code > Download ZIP)
git clone https://github.com/cr0312301124/PW-28-sistema-di-segmentazione-0312301124

# Entra nella cartella del progetto
cd PW-28-sistema-di-segmentazione-0312301124

# Crea un ambiente virtuale (NON OBBLIGATORIO)
python -m venv .venv

# Attiva l'ambiente virtuale
source .venv/bin/activate          # Linux/macOS
# oppure
.venv\Scripts\activate.bat         # Windows (CMD)
# oppure
.\.venv\Scripts\Activate.ps1       # Windows (PowerShell)

# Installa le dipendenze
pip install -r requirements.txt

#In alternativa, installare manualmente le librerie:
pip install numpy pandas scikit-learn matplotlib seaborn streamlit altair joblib

# Esegui l'intera pipeline (generazione → clustering)
python src/main.py
#Durante l’esecuzione vengono generati i dataset, il grafico del metodo del gomito, 
#i modelli salvati e il report di esecuzione, consultabile nella cartella logs.

# Avvia la dashboard
streamlit run src/app.py

#Al primo avvio potrebbe essere richiesto l’inserimento di un indirizzo email nel 
#terminale: sarà sufficiente premere invio lasciando il campo vuoto.
```

I risultati delle elaborazioni vengono salvati nella cartella `data/`, mentre nella cartella `logs/` è possibile consultare i report di esecuzione del programma.

## Parametri configurabili (`src/config.py`)

```python
NUM_CLIENTI = 600
SEED = 34296
RANDOM_STATE = 2004
DATA_DI_RIFERIMENTO = pd.Timestamp("2026-11-16")
```

La variabile `NUM_CLIENTI` indica quanti clienti verranno generati. Nella dimostrazione è impostata a 600. È consigliato utilizzare un numero di clienti compreso tra 300 e 600.

Le variabili `SEED` e `RANDOM_STATE` consentono di riprodurre i risultati a parità di configurazione e sono impostate rispettivamente a 34296 e 2004. Qualora si volesse generare un nuovo dataset di clienti, sarebbe possibile modificare il valore di `SEED`, mentre la modifica di `RANDOM_STATE` consentirebbe di ottenere una diversa inizializzazione dell'algoritmo K-Means.

La variabile `DATA_DI_RIFERIMENTO` rappresenta la base temporale utilizzata per la generazione delle date di iscrizione dei clienti. Nella dimostrazione è impostata al 16 novembre 2026.

Per riprodurre i risultati presentati nell’elaborato, è necessario mantenere i valori originali delle costanti presenti nel file `config.py`

## Struttura del progetto

```text
├── src/
│   ├── app.py                   # Dashboard Streamlit
│   ├── main.py                  # Pipeline completa
│   ├── config.py                # Percorsi e parametri globali
│   ├── generatore_dati.py       # Generazione del dataset sintetico
│   ├── preelaborazione.py       # Controlli di coerenza e standardizzazione
│   └── raggruppamento.py        # Gomito, silhouette e clustering finale
├── data/
│   ├── clienti.csv              # Dataset originale
│   ├── clienti_normalizzati.csv  # Dataset standardizzato
│   ├── clustered.csv            # Dataset con i cluster assegnati
│   └── gomito.png               # Grafico del metodo del gomito
├── pkl/
│   ├── scaler.pkl               # StandardScaler
│   └── kmeans.pkl               # Modello K-Means addestrato
├── logs/
│   └── report_esecuzione_*.txt   # Report delle elaborazioni
├── README.md
└── requirements.txt             # Dipendenze del progetto
```
