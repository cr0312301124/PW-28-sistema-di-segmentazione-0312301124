# PW-28-sistema-di-segmentazione

Progetto di machine learning per la segmentazione automatica della clientela di un'azienda di servizi, utilizzando l'algoritmo K-Means


## Esecuzione Online
È possibile usufruire di questo link per utilizzare la dashboard online: 
https://pw-28-sistema-di-segmentazione-0312301124.streamlit.app/


## Esecuzione in locale

```bash
# Scarica il progetto tramite git o browser
git clone https://github.com/cr0312301124/PW-28-sistema-di-segmentazione-0312301124

# Entra nella cartella del progetto
cd PW-28-sistema-di-segmentazione-0312301124

# Crea ambiente virtuale (non obbligatorio)
python -m venv .venv
source .venv/bin/activate          # Linux/Mac
# oppure
venv\Scripts\activate             # Windows

# Installa le dipendenze
pip install streamlit pandas scikit-learn joblib seaborn matplotlib altair numpy

# Come eseguire l'intera pipeline (generazione → clustering)
python src/main.py

# Come avviare la dashboard
streamlit run src/app.py
```






## Parametri configurabili (`config.py`)

```python
NUM_CLIENTI = 600
SEED = 34296
RANDOM_STATE = 2004
DATA_DI_RIFERIMENTO = pd.Timestamp("2026-11-16")
```
La variabile NUM_CLIENTI indica quanti clienti verranno generati, nella dimostrazione è impostato a 600

Le variabili SEED e RANDOM_STATE garantiscono la riproducibilità dei risultati a ogni esecuzione e i loro valori sono impostati rispettivamente a 34296 e 2004. Qualora si volesse generare un nuovo dataset di clienti, sarebbe necessario modificare il valore di SEED, mentre la modifica di RANDOM_STATE consentirebbe di ottenere una diversa inizializzazione dell'algoritmo K-Means.

La variabile DATA_DI_RIFERIMENTO, rappresenta la base temporale utilizzata per la generazione delle date di iscrizione dei clienti e per la definizione dei limiti del calendario della dashboard. Nella dimostrazione è impostata al 16 novembre 2026, 
## Struttura del progetto

```
├── src/
│   ├──app.py                   # Dashboard Streamlit
│   ├── main.py                 # Pipeline completa (generazione → clustering)
│   ├── config.py               # Percorsi e parametri globali
│   ├── generatore_dati.py      # Generazione dataset sintetico
│   ├── preelaborazione.py      # Pulizia + StandardScaler
│   └──raggruppamento.py        # gomito, Silhouette, clustering finale
├── data/
│   ├── clienti.csv
│   ├── clienti_normalizzati.csv
│   ├── clustered.csv
│   └── gomito.png
├── pkl/
│   ├── scaler.pkl
│   └── kmeans.pkl
├── logs/
│   └── report_esecuzione_*.txt
└── requirements.txt            # File necessario per la dashboard online
```
