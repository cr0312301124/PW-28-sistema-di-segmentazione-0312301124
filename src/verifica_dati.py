import random
from config import SEED,NUM_CLIENTI,RANDOM_STATE,nome_file
from generatore_dati import generatore
from sklearn.preprocessing import StandardScaler
import pandas as pd
from config import clienticsv
import sys


print("\n----------Esecuzione generatore_dati.py----------\n")
while True:
    random_seed = random.randint(0, 1000000)
    print("Seed = ", random_seed)
    generatore(random_seed,NUM_CLIENTI)

    scaler = StandardScaler()

    df = pd.read_csv(clienticsv)

    #pulizia di base
    df["data_iscrizione"] = pd.to_datetime(df["data_iscrizione"], errors="coerce") #conversione delle date da stringhe a date riconosciute da pandas

    #Controllo incongruenze approfondito
    info_clienti = [
        "richieste_ultimi_90_giorni",
        "richieste_totali",
        "importo_medio_eur",
        "importo_totale_eur",
        "giorni_dall_ultima_richiesta",
        "giorni_dall_iscrizione"
    ]

    for col in info_clienti:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    errori = {}

    def controllo(condizione, messaggio):
        for idx in df.index[condizione.fillna(False)]:
            cliente = df.loc[idx, "id"]

            if cliente not in errori:
                errori[cliente] = []

            errori[cliente].append(messaggio)

    #Controllo numeri mancanti e negativi
    for col in info_clienti:
        controllo(df[col].isna(),f"Valore mancante in {col}")
        controllo(df[col] < 0,f"Valore negativo in {col}")
    controllo(df["data_iscrizione"].isna(),"Data iscrizione mancante o non valida")

    #Richieste ultimi 90 giorni superiori alle richieste totali
    controllo(df["richieste_ultimi_90_giorni"] > df["richieste_totali"],"Richieste ultimi 90 giorni superiori alle richieste totali")

    #Ultima richiesta avvenuta prima dell'iscrizione
    controllo(df["giorni_dall_ultima_richiesta"] > df["giorni_dall_iscrizione"],"Ultima richiesta avvenuta prima dell'iscrizione")

    #Richieste negli ultimi 90 giorni ma ultima richiesta oltre 90 giorni fa
    controllo((df["giorni_dall_ultima_richiesta"] > 90) & (df["richieste_ultimi_90_giorni"] > 0),"Richieste negli ultimi 90 giorni ma ultima richiesta oltre 90 giorni fa")

    #Ultima richiesta entro 90 giorni ma nessuna richiesta recente
    controllo((df["giorni_dall_ultima_richiesta"] <= 90) & (df["richieste_totali"] > 0) & (df["richieste_ultimi_90_giorni"] == 0), "Ultima richiesta entro 90 giorni ma nessuna richiesta recente")

    #Cliente senza richieste totali ma con richieste recenti
    controllo((df["richieste_totali"] == 0) & (df["richieste_ultimi_90_giorni"] != 0),"Cliente senza richieste totali ma con richieste recenti")

    #Richieste ultimi 90 giorni superiori alle richieste totali
    controllo(df["richieste_ultimi_90_giorni"] > df["richieste_totali"],"Richieste ultimi 90 giorni superiori alle richieste totali")

    #Cliente senza richieste totali ma con richieste recenti
    controllo((df["richieste_totali"] == 0) & (df["richieste_ultimi_90_giorni"] != 0),"Cliente senza richieste totali ma con richieste recenti")

    #Cliente senza richieste ma con importo totale/medio positivo
    controllo((df["richieste_totali"] == 0) & (df["importo_totale_eur"] != 0),"Cliente senza richieste ma con importo totale positivo")
    controllo((df["richieste_totali"] == 0) & (df["importo_medio_eur"] != 0),"Cliente senza richieste ma con importo medio positivo")

    controllo((df["importo_medio_eur"] * df["richieste_totali"] - df["importo_totale_eur"]).abs() > 0.51, "Importo medio × richieste non coerente con importo totale")

    if errori:
        print("\nCLIENTI CON INCONGRUENZE")
        report = pd.DataFrame([{"id_cliente": cliente,
                "incongruenze": " | ".join(messaggi)
            }
            for cliente, messaggi in errori.items()
        ])
        print(report.to_string(index=False))
        print("\nTotale clienti con incongruenze:", len(report))
        sys.exit("Programma terminato per incongruenze")

    else:
        print("Nessuna incongruenza rilevata")
