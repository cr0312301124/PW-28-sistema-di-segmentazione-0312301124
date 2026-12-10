from config import SEED,NUM_CLIENTI,RANDOM_STATE,nome_file
from generatore_dati import generatore
from preelaborazione import prelab
from raggruppamento import gomito,silhouette,elab_finale
from contextlib import redirect_stdout

with open(nome_file, "w", encoding="utf-8") as file:
    with redirect_stdout(file):
        print("----------Valori di config.py----------")
        print("SEED: ", SEED)
        print("RANDOM_STATE: ", RANDOM_STATE)
        print("NUM_CLIENTI:", NUM_CLIENTI)
        print("\n----------Esecuzione generatore_dati.py----------\n")
        generatore(SEED,NUM_CLIENTI)
        print("\n----------Esecuzione preelaborazione.py----------\n")
        prelab()
        print("prelaborazione eseguita")
        print("\n----------Esecuzione raggruppamento.py----------\n")
        x = gomito(RANDOM_STATE)
        print("\n----------Gomito Generato----------")
        y, num_cluster = silhouette(RANDOM_STATE, x)
        print("\n----------Silohuette Completata----------")
        elab_finale(RANDOM_STATE, y, num_cluster)
