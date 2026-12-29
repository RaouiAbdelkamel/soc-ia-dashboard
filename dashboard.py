"""
Dashboard — AI-Powered Red Team & Blue Team
Projet de fin de module IA pour la cybersecurite (5CIR EMSI)

LANCEMENT :
    pip install streamlit pandas numpy matplotlib scikit-learn joblib
    streamlit run dashboard.py

Place ce fichier a cote du dossier 'processed' telecharge depuis ton Drive
(projet-ai/processed). Si le dossier est ailleurs, change DATA_DIR ci-dessous.
"""

import os
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

# -------------------------------------------------------------------
# Configuration
# -------------------------------------------------------------------
DATA_DIR = "processed"   # <-- change ici si ton dossier est ailleurs

st.set_page_config(page_title="SOC IA - Red & Blue Team", layout="wide")

# Resultats figes (issus de l'entrainement sur Colab)
METRIQUES = {
    "Logistic Regression": {"rappel": 0.996, "precision": 0.940, "f1": 0.967, "fn": 74,    "fp": 1274},
    "Random Forest":       {"rappel": 1.000, "precision": 1.000, "f1": 1.000, "fn": 4,     "fp": 0},
    "MLP PyTorch":         {"rappel": 0.998, "precision": 0.989, "f1": 0.994, "fn": 38,    "fp": 218},
    "Isolation Forest":    {"rappel": 0.029, "precision": 0.029, "f1": 0.029, "fn": 19389, "fp": 19315},
}
ADVERSARIAL = {"Modele sain": 0.998, "Sous attaque FGSM": 0.132, "Apres defense": 1.000}


@st.cache_data
def charger_predictions():
    # Predictions pre-calculees (evite tout probleme de version scikit-learn)
    fp = os.path.join(DATA_DIR, "y_proba.npy")
    fy = os.path.join(DATA_DIR, "y_test.npy")
    proba = np.load(fp) if os.path.exists(fp) else None
    y = np.load(fy) if os.path.exists(fy) else None
    return proba, y


# -------------------------------------------------------------------
# Barre laterale
# -------------------------------------------------------------------
st.sidebar.title("SOC IA")
st.sidebar.caption("Red Team & Blue Team")
page = st.sidebar.radio("Navigation", [
    "Vue d'ensemble",
    "Detection (modeles)",
    "Detection en direct",
    "SOAR - reponse",
    "Robustesse adversariale",
    "Demo bout-en-bout",
])

# -------------------------------------------------------------------
# 1. Vue d'ensemble
# -------------------------------------------------------------------
if page == "Vue d'ensemble":
    st.title("AI-Powered Red Team & Blue Team")
    st.markdown("Chaine complete : **tester -> detecter -> repondre -> resister**, "
                "dans un laboratoire isole.")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Flux analyses", "635 403")
    c2.metric("Variables", "78")
    c3.metric("Part d'attaques", "15,7 %")
    c4.metric("Modeles", "4")

    st.subheader("Scenarios Red Team captures au laboratoire")
    st.table(pd.DataFrame({
        "Scenario": ["S0 trafic normal", "S1 scan de ports (Nmap)", "S2 SSH brute force"],
        "Paquets":  [1074, 2805, 290],
        "Flux":     [59, 1103, 10],
    }))

    st.subheader("Perimetre autorise")
    st.info("Reseau host-only 192.168.56.0/24 - Kali (attaquant) + Metasploitable2 "
            "(cible), coupes d'Internet. Reponses automatiques simulees uniquement.")

# -------------------------------------------------------------------
# 2. Comparaison des modeles
# -------------------------------------------------------------------
elif page == "Detection (modeles)":
    st.title("Detection intelligente (module C)")

    df = pd.DataFrame(METRIQUES).T[["rappel", "precision", "f1", "fn", "fp"]]
    df.columns = ["Rappel", "Precision", "F1", "Attaques ratees", "Fausses alertes"]
    st.dataframe(df.style.format({"Rappel": "{:.3f}", "Precision": "{:.3f}", "F1": "{:.3f}"}))

    fig, ax = plt.subplots(figsize=(8, 4))
    noms = list(METRIQUES.keys())
    rappels = [METRIQUES[m]["rappel"] for m in noms]
    ax.bar(noms, rappels, color=["#4C72B0", "#55A868", "#C44E52", "#8172B2"])
    ax.set_ylabel("Rappel sur les attaques"); ax.set_ylim(0, 1.05)
    for i, v in enumerate(rappels):
        ax.text(i, v + 0.02, f"{v:.3f}", ha="center")
    plt.xticks(rotation=15)
    st.pyplot(fig)

    st.success("Les 3 modeles supervises detectent presque toutes les attaques. "
               "L'Isolation Forest (non supervise) echoue : une anomalie n'est pas "
               "une preuve d'attaque (C3).")

# -------------------------------------------------------------------
# 3. Detection en direct
# -------------------------------------------------------------------
elif page == "Detection en direct":
    st.title("Detection en direct (Random Forest)")
    proba_all, y_test = charger_predictions()

    if proba_all is None or y_test is None:
        st.warning(f"Fichiers y_proba.npy / y_test.npy introuvables dans '{DATA_DIR}/'. "
                   "Genere y_proba.npy dans Colab et place-le dans ce dossier.")
    else:
        i = st.slider("Choisir un flux a analyser", 0, len(y_test) - 1, 0)
        proba = float(proba_all[i])
        pred = "ATTAQUE" if proba > 0.5 else "NORMAL"
        vrai = "ATTAQUE" if y_test[i] == 1 else "NORMAL"

        c1, c2, c3 = st.columns(3)
        c1.metric("Prediction du modele", pred)
        c2.metric("Confiance", f"{proba:.1%}")
        c3.metric("Verite terrain", vrai)

        if pred == vrai:
            st.success("Prediction correcte")
        else:
            st.error("Erreur de prediction")

# -------------------------------------------------------------------
# 4. SOAR
# -------------------------------------------------------------------
elif page == "SOAR - reponse":
    st.title("SOAR - orchestration et reponse (module D)")

    chemin = os.path.join(DATA_DIR, "journal_audit_soar.json")
    if os.path.exists(chemin):
        with open(chemin, encoding="utf-8") as f:
            journal = json.load(f)
        df = pd.DataFrame(journal)
        st.subheader("Journal d'audit (D5)")
        st.dataframe(df[["horodatage", "source_ip", "scenario", "priorite",
                         "playbook", "decision_humaine", "resultat_simule"]])

        st.subheader("Detail d'une alerte")
        idx = st.selectbox("Alerte", range(len(df)),
                           format_func=lambda k: f"{df.iloc[k]['source_ip']} - {df.iloc[k]['scenario']}")
        alerte = df.iloc[idx]
        st.write(f"**Priorite :** {alerte['priorite']}  |  **Playbook :** {alerte['playbook']}")
        st.write("**Actions simulees :**")
        for a in alerte["actions_simulees"]:
            st.write("- " + a)
    else:
        st.warning(f"journal_audit_soar.json introuvable dans '{DATA_DIR}/'.")

# -------------------------------------------------------------------
# 5. Robustesse adversariale
# -------------------------------------------------------------------
elif page == "Robustesse adversariale":
    st.title("Robustesse adversariale (module E)")
    st.markdown("Un attaquant maquille ses flux (FGSM) pour echapper au detecteur, "
                "puis on durcit le modele par entrainement adversarial.")

    fig, ax = plt.subplots(figsize=(7, 4))
    etapes = list(ADVERSARIAL.keys())
    vals = list(ADVERSARIAL.values())
    ax.bar(etapes, vals, color=["#55A868", "#C44E52", "#4C72B0"])
    ax.set_ylabel("Rappel sur les attaques"); ax.set_ylim(0, 1.05)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.02, f"{v:.3f}", ha="center")
    st.pyplot(fig)

    c1, c2, c3 = st.columns(3)
    c1.metric("Modele sain", "99,8 %")
    c2.metric("Sous attaque", "13,2 %", delta="-86,6 %")
    c3.metric("Apres defense", "100 %", delta="+86,8 %")

    st.warning("Message cle : un modele performant n'est pas forcement robuste. "
               "La defense (entrainement adversarial) restaure la detection.")

# -------------------------------------------------------------------
# 6. Demo bout-en-bout
# -------------------------------------------------------------------
elif page == "Demo bout-en-bout":
    st.title("Demonstration bout-en-bout (section 9)")
    etapes = [
        ("1. Evenement", "Un scan Nmap ou un brute force SSH est declenche dans le laboratoire."),
        ("2. Collecte", "tcpdump capture le trafic, CICFlowMeter le transforme en flux (CSV)."),
        ("3. Detection", "Le Random Forest classe le flux et affiche l'alerte sur le dashboard."),
        ("4. Reponse SOAR", "Un playbook est choisi, une action est simulee et tracee (ticket, blocage fictif)."),
        ("5. Adversarial", "Une variante FGSM fait chuter la detection, la defense la restaure."),
    ]
    for titre, desc in etapes:
        st.subheader(titre)
        st.write(desc)
        st.divider()
    st.success("Chaine complete validee : tester -> detecter -> repondre -> resister.")
