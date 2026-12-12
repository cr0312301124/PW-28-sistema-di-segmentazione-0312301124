import random
from config import SEED,NUM_CLIENTI,RANDOM_STATE,nome_file
from generatore_dati import generatore
from contextlib import redirect_stdout

print("\n----------Esecuzione generatore_dati.py----------\n")
while True:
    random_seed = random.randint(0, 1000000)
    print("Seed = ", random_seed)
    generatore(random_seed,NUM_CLIENTI)