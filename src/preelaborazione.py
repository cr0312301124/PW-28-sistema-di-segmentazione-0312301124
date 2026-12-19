import pandas as pd
import joblib
from sklearn.preprocessing import StandardScaler
from config import clienticsv,scalerpkl,clienti_normalizzaticsv

def prelab():
    scaler = StandardScaler()

    df = pd.read_csv(clienticsv)

    #Analisi del CSV generato da "generatore_dati.py"
    print("---Analisi generale dataset")
    print("numero righe e colonne", df.shape) #dimensioni del csv
    df.info() #Tipi di dati + eventuali valori mancanti
    print(df.describe())

    print("---Controllo qualità dati")
    print("ID duplicati:", df["id"].duplicated().sum()) #ricerca duplicati
    print("Righe duplicate:", df.duplicated().sum())

    print("---Distribuzione Clienti")
    print(df["servizio_preferito"].value_counts()) #servizio più usato
    print(df["zona"].value_counts()) #statistiche zone

    #pulizia di base
    df["data_iscrizione"] = pd.to_datetime(df["data_iscrizione"], errors="coerce") #conversione delle date da stringhe a date riconosciute da pandas
    print(df["data_iscrizione"].dtype)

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

    print("----Controllo incongruenze----")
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
    else:
        print("Nessuna incongruenza rilevata")

    #selezione variabili
    record = [
        "richieste_ultimi_90_giorni",
        "importo_medio_eur",
        "giorni_dall_ultima_richiesta",
        "giorni_dall_iscrizione"
    ]

    x = df[record].copy() #matrice
    print(x.head())
    print(x.shape)

    #normalizzazione
    x_normalizzato = scaler.fit_transform(x)
    x_normalizzato = pd.DataFrame(
        x_normalizzato,
        columns=record,
        index=x.index
    )

    print(x_normalizzato.head())
    print(x_normalizzato.shape)
    print(x_normalizzato.describe())
    print("Media:", x_normalizzato.mean())
    print("Deviazione standard:", x_normalizzato.std(ddof=0))

    #Esportazione dati normalizzati
    x_normalizzato.to_csv(clienti_normalizzaticsv, index=False)
    print("dati normalizzati salvati in data")

    #joblib
    joblib.dump(scaler, scalerpkl)
    return