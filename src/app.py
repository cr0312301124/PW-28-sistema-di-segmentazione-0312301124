import streamlit as st
import pandas as pd
import joblib
import seaborn as sns
import matplotlib.pyplot as plt
import altair as alt
import streamlit as st
from contextlib import redirect_stdout
from datetime import datetime
from config import clusteredcsv,kmeanspkl,scalerpkl,gomitopng,cartella_logs,DATA_DI_RIFERIMENTO
from generatore_dati import generatore
from preelaborazione import prelab
from raggruppamento import gomito,silhouette,elab_finale

nome_file = cartella_logs / f"report_esecuzione_{datetime.now():%Y%m%d_%H%M%S}.txt"


st.set_page_config(
    page_title="Project Work",
    layout="wide" 
)


def nuovo_cliente(scaler, modello):
    with st.expander("Regole per l'inserimento"):
        st.markdown("""
        Per garantire la coerenza dei dati inseriti:

        - I giorni trascorsi dall'ultima richiesta non possono
        superare i giorni trascorsi dall'iscrizione.
        - Se sono presenti richieste negli ultimi 90 giorni,
        l'ultima richiesta deve risalire al massimo a 90 giorni fa.
        - Se non sono presenti richieste negli ultimi 90 giorni,
        l'ultima richiesta deve risalire ad almeno 91 giorni fa.
        - L'importo medio per richiesta deve essere maggiore di zero.
        """)

    with st.form("nuovo_cliente"):
        richieste = st.number_input("Richieste ultimi 90 giorni", min_value=0)
        importo = st.number_input("Importo medio in euro", min_value=0.0)
        ultima = st.number_input("giorni dall'ultima richiesta", min_value=0)
        iscrizione = st.number_input("giorni dall'iscrizione", min_value=0)
        invia = st.form_submit_button("Assegna")

    if invia:
        incoerenze = []
        if ultima > iscrizione: incoerenze.append("I giorni dall'ultima richiesta non possono essere superiori ai giorni dall'iscrizione")
        if richieste > 0 and ultima > 90: incoerenze.append("Sono presenti richieste negli ultimi 90 giorni, ma i giorni dall'ultima richiesta sono maggiori di 90")
        if richieste == 0 and ultima <= 90: incoerenze.append("Le richieste negli ultimi 90 giorni sono zero, ma i giorni dall'ultima richiesta sono minori o uguali di 90")
        if importo == 0: incoerenze.append("L'importo medio non può essere zero")
        if incoerenze:
            for inc in incoerenze:
                st.error(inc)
        else:
            dati = pd.DataFrame([[richieste, importo, ultima, iscrizione]],
                columns=[
                "richieste_ultimi_90_giorni",
                "importo_medio_eur",
                "giorni_dall_ultima_richiesta",
                "giorni_dall_iscrizione"
                ]
            )

            cluster = modello.predict(scaler.transform(dati))[0]
            st.success(f"Cliente appartente al cluster {cluster}")

def filtri_clienti(df):

    df["data_iscrizione"] = pd.to_datetime(df["data_iscrizione"])

    col1, col2, col3 = st.columns(3)

    with col1:
        zona = st.selectbox("Zona", ["Tutte"] + sorted(df["zona"].unique()))
    with col2:
        servizio = st.selectbox("Servizio preferito", ["Tutti"] + sorted(df["servizio_preferito"].unique()))
    with col3:
        data_min = (DATA_DI_RIFERIMENTO - pd.Timedelta(days=319)).date()
        data_max = (DATA_DI_RIFERIMENTO - pd.Timedelta(days=1)).date()

        periodo = st.date_input("Periodo di iscrizione",value=(data_min, data_max),min_value=data_min,max_value=data_max)

    if zona != "Tutte":
        df = df[df["zona"] == zona]
    if servizio != "Tutti":
        df = df[df["servizio_preferito"] == servizio]
    if isinstance(periodo, tuple) and len(periodo) == 2:
        df = df[df["data_iscrizione"].dt.date.between(*periodo)]

    return df

def a(df):


    st.header("Profili dei gruppi individuati")

    colonne = [
        "richieste_ultimi_90_giorni",
        "importo_medio_eur",
        "importo_totale_eur",
        "giorni_dall_ultima_richiesta",
        "giorni_dall_iscrizione"
    ]

    numero_clienti = df.groupby("cluster")["id"].nunique()
    profili = df.groupby("cluster")[colonne].mean()
    profili.insert(0,"numero_clienti", numero_clienti)

    st.dataframe(
        profili.round(2),
        use_container_width=True,
        column_config={
            "importo_totale_eur": "Importo_totale_medio_eur"
        }
    )

    st.header("Grafico a dispersione")

    tab_interattivo, tab_statico = st.tabs(["interattivo","statico"]) 

    #GRAFICO INTERATTIVO
    with tab_interattivo:
        st.write("Mettendo il cursore sopra a un puntino è possibile leggere informazioni aggiuntive a esso")
        grafico = alt.Chart(df).mark_circle(size=70).encode(
            x=alt.X(
                "giorni_dall_ultima_richiesta:Q",
                title="Giorni dall'ultima richiesta"
            ),
            y=alt.Y(
                "importo_medio_eur:Q",
                title="Importo medio (€)"
            ),
            color=alt.Color(
                "cluster:N",
                scale=alt.Scale(scheme="viridis"),
                legend=alt.Legend(title="Cluster")
            ),
            tooltip=[
                "giorni_dall_ultima_richiesta",
                "importo_medio_eur",
                "id",
                "cluster",
                "zona",
                "servizio_preferito",
                "richieste_ultimi_90_giorni",
                "importo_totale_eur",
                "giorni_dall_iscrizione"
            ]
        ).properties(
            height=400
        ).interactive()

        st.altair_chart(grafico, use_container_width=True)

        #GRAFICO STATICO
        with tab_statico:
                fig, ax = plt.subplots(figsize=(18,5))
                sns.scatterplot(
                    data=df,
                    x="giorni_dall_ultima_richiesta",
                    y="importo_medio_eur",
                    hue="cluster",
                    palette="viridis",
                    s=70,
                    ax=ax
                )
        
        
                ax.set_title("Segmentazione dei clienti")
                ax.set_xlabel("giorni_dall_ultima_richiesta")
                ax.set_ylabel("importo_medio_eur")
                ax.legend(title="Cluster")
                st.pyplot(fig, use_container_width=True)
                plt.close(fig)
    return

#navbar
debugmode = False
if debugmode:
    col1, col2, col3 = st.columns([3, 1, 1])

    with col1:
        df = pd.read_csv(clusteredcsv)
        df = filtri_clienti(df)
    with col2:
        st.write("")
        st.write("")
        with st.popover("Aggiungi cliente"):
            scaler = joblib.load(scalerpkl)
            modello = joblib.load(kmeanspkl)
            nuovo_cliente(scaler, modello)
    with col3:
        mostra_editor = st.checkbox("Debug Mode")
else:
    col1, col2, = st.columns([3, 1])
    mostra_editor = False
    with col1:
        df = pd.read_csv(clusteredcsv)
        df = filtri_clienti(df)
    with col2:
        st.write("")
        st.write("")
        with st.popover("Aggiungi cliente"):
            scaler = joblib.load(scalerpkl)
            modello = joblib.load(kmeanspkl)
            nuovo_cliente(scaler, modello)

if mostra_editor:
    st.header("Debug Mode")
    st.write("Questa è una funzionalità extra del progetto, utilizzata per effettuare test e generare nuovi dataset. Non è necessaria per il normale utilizzo della dashboard.")

    col1, col2, col3 = st.columns([1, 1, 1])

    with col1:
        Seed = st.number_input("Seed", value=34296)
    with col2:
        Random_state = st.number_input("random_state", value=2004)
    with col3:
        Clienti = st.number_input("Numero clienti", value=600, min_value=300, max_value=600)
    
    
    

    if st.button("Genera"):
        with open(nome_file, "w", encoding="utf-8") as file:
            with redirect_stdout(file):
                generatore(Seed,Clienti)
                print("generazione completata")
                prelab()
                print("prelaborazione eseguita")
                x = gomito(Random_state)
                print("gomito generato")
                y, num_cluster = silhouette(Random_state, x)
                print("silhouette completata")
                elab_finale(Random_state, y, num_cluster)
                print("elaborato finale")
                #st.image(gomitopng)
                st.success("Nuovi dati generati!")

                a(df)
else:
     a(df)