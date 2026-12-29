# SOC IA — Red Team & Blue Team

Tableau de bord Streamlit en français pour explorer la détection d’attaques réseau et la réponse simulée aux alertes. Ce projet pédagogique compare quatre modèles et permet d’examiner les prédictions du Random Forest sur **127 081 flux de test**.

## Démarrage

Utiliser Python 3.11 et un dossier au chemin court sous Windows.

```sh
git clone https://github.com/RaouiAbdelkamel/soc-ia-dashboard.git
cd soc-ia-dashboard
```

### Windows (PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\Lancer_dashboard.cmd
```

### Linux et macOS

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run dashboard.py --server.address=127.0.0.1
```

Ouvrir [le tableau de bord local](http://127.0.0.1:8501). Lancer les commandes depuis la racine du dépôt pour que l’application trouve le dossier `processed/`.

## Explorer les résultats

Dans **Détection en direct**, choisir le flux 0 pour voir une attaque détectée, le flux 1 pour du trafic normal et le flux 44 696 pour une attaque manquée. La page utilise des prédictions précalculées. Le champ « Confiance » indique la probabilité d’une attaque. Au-dessus de 50 %, le flux est classé comme attaque.

| Classe réelle | Prédit normal | Prédit attaque |
| --- | ---: | ---: |
| Normal | 107 112 | 0 |
| Attaque | 4 | 19 965 |

Dans **SOAR - réponse**, sélectionner une des huit alertes pour consulter les actions simulées. La comparaison des modèles et la page de robustesse présentent les résultats enregistrés des expériences. La démonstration décrit les étapes du laboratoire. L’application ne capture aucun trafic et n’applique aucun blocage réseau.

## Fichiers du projet

- `dashboard.py` contient les six pages de l’application.
- `processed/y_test.npy`, `processed/y_proba.npy` et `processed/journal_audit_soar.json` alimentent le tableau de bord.
- `processed/model_rf.pkl`, `processed/features.pkl` et `processed/X_test.npy` regroupent le modèle Random Forest, les noms des 78 variables et les entrées de test. Le modèle a été enregistré avec scikit-learn 1.6.1. Le tableau de bord fonctionne sans charger ces fichiers.
