import streamlit as st
import sqlite3
import pandas as pd
from datetime import date
import numpy as np
import plotly.express as px

# --- 1. CONFIGURATION ET INITIALISATION ---
st.set_page_config(page_title="AgroPredict", layout="wide")

def create_connection():
    return sqlite3.connect('elevage.db')

def initialiser_bdd():
    conn = create_connection()
    cursor = conn.cursor()
    # Suppression de la colonne 'enclos' dans la structure
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS porcs (
            id_porc TEXT PRIMARY KEY,
            race TEXT,
            sexe TEXT,
            region TEXT
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS mesures (
            id_mesure INTEGER PRIMARY KEY AUTOINCREMENT,
            id_porc TEXT,
            date_mesure DATE,
            poids REAL,
            aliment_type TEXT,
            aliment_quantite REAL,
            frequence_repas TEXT,
            FOREIGN KEY (id_porc) REFERENCES porcs (id_porc)
        )
    ''')
    conn.commit()
    conn.close()

initialiser_bdd()

# --- 2. CHARGEMENT DES DONNÉES ---
conn = create_connection()
df_porcs = pd.read_sql_query("SELECT * FROM porcs", conn)
df_mesures = pd.read_sql_query("SELECT * FROM mesures", conn)
conn.close()

# --- DESIGN HEADER ---
st.markdown("""
    <div style="background-color:#2ecc71;padding:15px;border-radius:10px;margin-bottom:20px">
    <h1 style="color:white;text-align:center;margin:0;">🐖 AgroPredict</h1>
    <p style="color:white;text-align:center;margin:0;">Analyse de Données & Performance Géographique</p>
    </div> 
    """, unsafe_allow_html=True)

# --- 3. BARRE LATÉRALE (SIDEBAR) ---
st.sidebar.header("📝 Saisie des Données")

# --- ÉTAPE 1 : NOUVEL ANIMAL (ENCLOS SUPPRIMÉ) ---
with st.sidebar.expander("🆕 Ajouter un Animal", expanded=False):
    liste_races = ["Large black", "Large White", "Landrace", "Piétrain", "Naïma", "Duroc", "➕ Autre..."]
    choix_race = st.selectbox("Race ou Appellation", liste_races)
    race_f = st.text_input("Saisir manuellement") if choix_race == "➕ Autre..." else choix_race
    
    region_p = st.selectbox("Région (Cameroun)", ["Adamaoua", "Centre", "Est", "Extrême-Nord", "Littoral", "Nord", "Nord-Ouest", "Ouest", "Sud", "Sud-Ouest"])
    id_p = st.text_input("ID du Porc (ex: P-001)")
    sexe_p = st.radio("Sexe", ["Mâle", "Femelle"], horizontal=True)
    
    if st.button("Enregistrer l'animal"):
        if id_p:
            conn = create_connection()
            # Vérification préalable pour éviter le bug du double message
            existe = conn.execute("SELECT 1 FROM porcs WHERE id_porc = ?", (id_p,)).fetchone()
            if existe:
                st.error(f"L'ID {id_p} existe déjà !")
                conn.close()
            else:
                conn.execute("INSERT INTO porcs (id_porc, race, sexe, region) VALUES (?, ?, ?, ?)", 
                             (id_p, race_f, sexe_p, region_p))
                conn.commit()
                conn.close()
                st.rerun()

# --- ÉTAPE 2 : PESÉE ET ALIMENTATION ---
with st.sidebar.expander("🥣 Pesée & Alimentation", expanded=True):
    ids = df_porcs['id_porc'].unique() if not df_porcs.empty else ["Aucun"]
    id_sel = st.selectbox("Sélectionner le Porc", ids)
    date_p = st.date_input("Date de la mesure", date.today())
    poids_p = st.number_input("Poids (kg)", min_value=0.0)
    
    st.markdown("---")
    st.write("**Données d'analyse**")
    type_alim = st.selectbox("Aliment donné", ["Provende", "Maïs", "Concentré", "Mélange Local", "Reste de cuisine"])
    quantite_alim = st.number_input("Quantité d'aliment (kg)", min_value=0.0)
    freq_alim = st.select_slider("Fréquence de repas", options=["1", "2", "3", "Ad libitum"])
    
    if st.button("Enregistrer le suivi"):
        conn = create_connection()
        conn.execute("INSERT INTO mesures (id_porc, date_mesure, poids, aliment_type, aliment_quantite, frequence_repas) VALUES (?, ?, ?, ?, ?, ?)",
                     (id_sel, date_p, poids_p, type_alim, quantite_alim, freq_alim))
        conn.commit() ; conn.close()
        st.rerun()

st.sidebar.markdown("---")

# --- ÉTAPE 3 : ZONE DE SUPPRESSION ---
with st.sidebar.expander("🗑️ Zone de danger (Suppression)"):
    id_a_supprimer = st.text_input("ID du porc à retirer")
    if st.button("Confirmer la suppression définitive"):
        if id_a_supprimer:
            conn = create_connection()
            conn.execute("DELETE FROM mesures WHERE id_porc = ?", (id_a_supprimer,))
            conn.execute("DELETE FROM porcs WHERE id_porc = ?", (id_a_supprimer,))
            conn.commit() ; conn.close()
            st.rerun()

# --- 4. RÉSUMÉ RAPIDE (METRICS RÉTABLIES) ---
if not df_porcs.empty:
    m1, m2, m3 = st.columns(3)
    m1.metric("Total Sujets", f"{len(df_porcs)} têtes")
    m2.metric("Région actuelle", df_porcs['region'].iloc[-1])
    m3.metric("Statut", "Connecté", "Online")

# --- 5. ONGLETS ---
st.markdown("""<style>button[data-baseweb="tab"] p { font-size: 24px; font-weight: bold; }</style>""", unsafe_allow_html=True)
tab1, tab2, tab3 = st.tabs(["📋 Liste", "📈 Statistiques & Répartition", "🔮 Intelligence Artificielle"])

with tab1:
    st.subheader("Registre du Cheptel")
    st.dataframe(df_porcs, use_container_width=True, hide_index=True)

with tab2:
    if not df_porcs.empty:
        st.subheader("1. Répartition du Cheptel")
        cl, cr = st.columns(2)
        with cl:
            st.write("**Par Race**")
            st.bar_chart(df_porcs['race'].value_counts(), color='#2ecc71')
        with cr:
            st.write("**Par Sexe**")
            df_sexe = df_porcs['sexe'].value_counts().reset_index()
            df_sexe.columns = ['Sexe', 'Nombre']
            fig = px.pie(df_sexe, values='Nombre', names='Sexe', color_discrete_sequence=['#3498db', '#e74c3c'], hole=0.4)
            st.plotly_chart(fig, use_container_width=True)
        
        st.divider()
        st.subheader("2. Analyse des Performances")
        c1, c2 = st.columns(2)
        with c1:
            st.write("**Impact Régional (Poids)**")
            df_merged = pd.merge(df_mesures, df_porcs, on="id_porc") if not df_mesures.empty else pd.DataFrame()
            if not df_merged.empty:
                fig_reg = px.box(df_merged, x="region", y="poids", color="region")
                st.plotly_chart(fig_reg, use_container_width=True)
        with c2:
            st.write("**Efficacité de l'Alimentation**")
            if not df_mesures.empty:
                fig_alim = px.bar(df_mesures, x="aliment_type", y="poids", color="frequence_repas")
                st.plotly_chart(fig_alim, use_container_width=True)
    else:
        st.warning("Ajoutez des données pour voir les statistiques.")

with tab3:
    st.subheader("🔮 Diagnostic Intelligent & Rentabilité")
    poids_cible = st.slider("Objectif de poids pour la vente (kg)", 60, 150, 90)
    
    if not df_mesures.empty:
        animal_analyse = st.selectbox("Choisir un sujet pour l'analyse", df_porcs['id_porc'].unique())
        df_indiv = df_mesures[df_mesures['id_porc'] == animal_analyse].copy()
        
        if len(df_indiv) >= 2:
            gain_total = df_indiv['poids'].max() - df_indiv['poids'].min()
            conso_totale = df_indiv['aliment_quantite'].sum()
            ic_indiv = conso_totale / gain_total if gain_total > 0 else 0
            
            df_indiv['date_mesure'] = pd.to_datetime(df_indiv['date_mesure'])
            jours = (df_indiv['date_mesure'].max() - df_indiv['date_mesure'].min()).days
            gmq = gain_total / jours if jours > 0 else 0
            
            c1, c2, c3 = st.columns(3)
            c1.metric("Indice (IC)", f"{ic_indiv:.2f}", "Rendement")
            c2.metric("Croissance/Jour", f"{gmq:.3f} kg/j")
            
            poids_actuel = df_indiv['poids'].iloc[-1]
            jours_rest = (poids_cible - poids_actuel) / gmq if gmq > 0 and poids_actuel < poids_cible else 0
            c3.metric(f"Vente ({poids_cible}kg)", f"{int(jours_rest)} jours restants")
            
            st.info(f"💡 **Analyse IA :** Sujet {animal_analyse} en région {df_porcs[df_porcs['id_porc']==animal_analyse]['region'].values[0]}.")
            st.line_chart(df_indiv, x='date_mesure', y='poids')
        else:
            st.info("Besoin de 2 pesées minimum pour cet animal.")