import streamlit as st
from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from fpdf import FPDF
import tempfile
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Chemins absolus pour éviter les erreurs de fichier non trouvé
CSV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stock.csv")
SALES_CSV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sales.csv")
HISTORY_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "orders_history.csv")
LOGO_PATH = r"C:\Users\pc\Documents\Projet_python\stock_logo.jpeg"

# ================= CONFIG EMAIL =================
# ⚠️ REMPLACEZ CES VALEURS PAR LES VÔTRES ⚠️
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_SENDER = "wissalelgharrassy@gmail.com"
EMAIL_PASSWORD = "votre_mot_de_passe_app" # ⚠️ REMPLACER PAR VOTRE MOT DE PASSE D'APPLICATION GMAIL
EMAIL_RECEIVER = "wissalelgharrassy@gmail.com"

def send_alert_email(products_in_danger):
    """Envoie un email automatique si rupture de stock"""
    if not products_in_danger:
        return

    subject = f"⚠️ ALERTE STOCK : {len(products_in_danger)} produits en danger !"
    
    body = "<h2>Alerte Rupture de Stock</h2>"
    body += "<p>Les produits suivants ont un stock critique ou sont proches de la rupture :</p><ul>"
    
    for p in products_in_danger:
        body += f"<li><b>{p['Produit']}</b> : Stock Actuel = {p['Stock_Actuel']} (Jours restants : {round(p['Jours_Restants'], 1)})</li>"
    
    body += "</ul><p>Merci de faire le réapprovisionnement nécessaire.</p>"

    msg = MIMEMultipart()
    msg['From'] = EMAIL_SENDER
    msg['To'] = EMAIL_RECEIVER
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'html'))

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        text = msg.as_string()
        server.sendmail(EMAIL_SENDER, EMAIL_RECEIVER, text)
        server.quit()
        return True
    except Exception as e:
        return str(e)

# ================= CONFIG =================
st.set_page_config(page_title="Gestion des Stocks", layout="wide")

# ================= STYLE GLOBAL (SANS GRIS) =================
def apply_theme():
    st.markdown("""<style>
    /* Fond principal */
    .stApp {
        background-image: url("https://png.pngtree.com/thumb_back/fw800/background/20201104/pngtree-technology-background-binary-computer-code-vector-illustration-image_458703.jpg");
        background-size: cover;
        background-attachment: fixed;
    }
    
    /* Textes */
    h1, h2, h3, h4, p, span, div, label { color: #f5f7fa !important; }

    /* Menu Latéral (Sidebar) - Suppression du gris */
    [data-testid="stSidebar"] {
        background-color: rgba(10, 20, 50, 0.95) !important;
        border-right: 2px solid #4cc9f0;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #4cc9f0 !important;
        font-weight: bold;
    }

    /* Cartes produits */
    .card { 
        background: rgba(20, 30, 60, 0.85); 
        padding: 15px; 
        border-radius: 16px; 
        text-align: center; 
        border: 1px solid #4cc9f0;
        margin-bottom: 20px;
    }
    
    /* Boutons de produits et export (Style Cyberpunk) */
    div.stButton>button, div.stDownloadButton>button {
        background: rgba(76, 201, 240, 0.1) !important;
        color: #4cc9f0 !important;
        border: 1px solid #4cc9f0 !important;
        border-radius: 8px !important;
        width: 100%;
        transition: all 0.3s ease;
        text-transform: uppercase;
        font-weight: bold;
    }
    div.stButton>button:hover, div.stDownloadButton>button:hover {
        background: #4cc9f0 !important;
        color: #141e3c !important;
        box-shadow: 0 0 15px #4cc9f0;
    }

    /* Inputs et autres éléments */
    .stTextInput>div>div>input, .stNumberInput>div>div>input, .stSelectbox>div>div>div, .stTextArea>div>div>textarea {
        background-color: #141e3c !important;
        color: white !important;
        border: 1px solid #4cc9f0 !important;
    }
    
    /* Couleur du texte dans les listes déroulantes */
    .stSelectbox div[data-baseweb="select"] span {
        color: white !important;
    }
    
    /* Option sélectionnée */
    ul[data-testid="stSelectboxVirtualDropdown"] li {
        background-color: #141e3c !important;
        color: white !important;
    }
    ul[data-testid="stSelectboxVirtualDropdown"] li:hover {
        background-color: #4cc9f0 !important;
        color: #141e3c !important;
    }

    /* Style pour la boîte de dialogue (Modal) */
    div[role="dialog"] {
        background-color: rgba(20, 30, 60, 0.95) !important;
        border: 2px solid #4cc9f0;
        border-radius: 16px;
        color: #f5f7fa !important;
    }
    
    /* Couleur des textes dans la modale */
    div[role="dialog"] h1, div[role="dialog"] h2, div[role="dialog"] h3, 
    div[role="dialog"] p, div[role="dialog"] div, div[role="dialog"] label, div[role="dialog"] span {
        color: #f5f7fa !important;
    }
    </style>""", unsafe_allow_html=True)

apply_theme()

# ================= DATA =================
@st.cache_data
def load_data():
    try:
        df = pd.read_csv(CSV_PATH)
        # Assurer que les colonnes numériques sont bien typées
        
        df["Prevision_30j"] = df["Consommation_Journaliere"] * 30
        df["Valeur_Stock"] = df["Stock_Actuel"] * df["Prix_Unitaire"]
        return df
    except:
        # En cas d'erreur ou fichier vide, retourner un DF vide avec TOUTES les colonnes nécessaires
        return pd.DataFrame(columns=["Produit", "Categorie", "Prix_Unitaire", "Stock_Actuel", "Consommation_Journaliere", "Image_URL", "Description", "Prevision_30j", "Valeur_Stock"])

def load_history():
    try:
        return pd.read_csv(HISTORY_PATH)
    except:
        return pd.DataFrame(columns=["Date", "Action", "Produit", "Quantite", "Utilisateur"])

def log_history(action, product, qty, user="admin"):
    """Enregistre une action dans l'historique"""
    try:
        if os.path.exists(HISTORY_PATH):
            df_hist = pd.read_csv(HISTORY_PATH)
        else:
            df_hist = pd.DataFrame(columns=["Date", "Action", "Produit", "Quantite", "Utilisateur"])
            
        new_entry = {
            "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Action": action,
            "Produit": product,
            "Quantite": qty,
            "Utilisateur": user
        }
        df_hist = pd.concat([df_hist, pd.DataFrame([new_entry])], ignore_index=True)
        # Garder seulement les 1000 dernières entrées pour éviter un fichier trop lourd
        if len(df_hist) > 1000:
            df_hist = df_hist.tail(1000)
        df_hist.to_csv(HISTORY_PATH, index=False)
    except Exception as e:
        print(f"Erreur historique: {e}")

# ================= LOGIN LOGIC =================
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

def login_page():
    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        # Logo + Titre InvoTech
        col_log_img, col_log_text = st.columns([1, 3])
        with col_log_img:
            if os.path.exists(LOGO_PATH):
                st.image(LOGO_PATH, width=80)
        with col_log_text:
             st.markdown("<h1 style='text-align: left; color: #4cc9f0; margin-top: 10px; font-size: 30px;'>InvoTech</h1>", unsafe_allow_html=True)
        st.title("🔐 Connexion")
        user = st.text_input("Utilisateur")
        pwd = st.text_input("Mot de passe", type="password")
        if st.button("Entrer"):
            if user == "admin" and pwd == "1234":
                st.session_state['logged_in'] = True
                st.rerun()
            else: st.error("Échec")
        st.markdown("</div>", unsafe_allow_html=True)

# ================= APP PRINCIPALE =================
if not st.session_state['logged_in']:
    login_page()
else:
    df = load_data()
    
    # Menu latéral stylisé (Logo + Titre côte à côte)
    col_sb_logo, col_sb_title = st.sidebar.columns([1, 3])
    with col_sb_logo:
        if os.path.exists(LOGO_PATH):
            st.image(LOGO_PATH, width=60)
    with col_sb_title:
        st.markdown(
            "<h1 style='text-align: left; font-size: 20px; color: #4cc9f0; margin-top: 0;'>InvoTech</h1>", 
            unsafe_allow_html=True
        )
    st.sidebar.title("🚀 NAVIGATION")
    page = st.sidebar.radio("Aller vers :", ["📊 Dashboard", "🖥️ Produits", "💰 Ventes", "📜 Historique", "📈 Prévision", "➕ Ajouter"])
    
    if st.sidebar.button("🚪 Déconnexion"):
        st.session_state['logged_in'] = False
        st.rerun()

    # --- DASHBOARD ---
    if page == "📊 Dashboard":
        st.title("📊 Tableau de Bord")
        c1, c2, c3 = st.columns(3)
        c1.metric("Stock total", int(df["Stock_Actuel"].sum()))
        c2.metric("Consommation", round(df["Consommation_Journaliere"].sum(), 1))
        
        # Calcul du Chiffre d'Affaires depuis sales.csv
        total_revenue = 0
        if os.path.exists(SALES_CSV_PATH):
            try:
                sales_df = pd.read_csv(SALES_CSV_PATH)
                if not sales_df.empty and "Total" in sales_df.columns:
                    total_revenue = sales_df["Total"].sum()
            except:
                pass
        
        c3.metric("Chiffre d'Affaires (MAD)", f"{int(total_revenue):,}".replace(",", " "))
        
        # (Graphiques ici...)
        # (Graphiques ici...)
        col_g1, col_g2 = st.columns(2)
        
        with col_g1:
            st.subheader("Consommation Journalière")
            fig1 = px.bar(df, x="Produit", y="Consommation_Journaliere", color_discrete_sequence=["#4cc9f0"])
            fig1.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="white")
            st.plotly_chart(fig1, use_container_width=True)

        with col_g2:
            st.subheader("Répartition par Catégorie")
            fig3 = px.pie(df, names='Categorie', color_discrete_sequence=["#4cc9f0", "#4895ef", "#4361ee", "#7209b7", "#f72585"])
            fig3.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="white", legend=dict(font=dict(color="white")))
            st.plotly_chart(fig3, use_container_width=True)

        st.subheader("Stock Actuel vs Prévision 30j")
        fig2 = go.Figure()
        fig2.add_bar(x=df["Produit"], y=df["Stock_Actuel"], name="Stock Actuel", marker_color="#4361ee")
        fig2.add_bar(x=df["Produit"], y=df["Prevision_30j"], name="Prévision 30j", marker_color="#f72585")
        fig2.update_layout(barmode="group", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="white")
        st.plotly_chart(fig2, use_container_width=True)

        st.markdown("---")
        if st.button("📥 Télécharger Rapport PDF"):
            try:
                pdf = FPDF()
                pdf.add_page()
                pdf.set_font("Arial", size=12)
                
                # Titre
                pdf.set_font("Arial", 'B', 16)
                pdf.cell(200, 10, txt="Rapport de Gestion de Stock", ln=True, align='C')
                pdf.ln(10)
                
                # Métriques Globales
                pdf.set_font("Arial", 'B', 12)
                pdf.cell(200, 10, txt="Résumé Global :", ln=True)
                pdf.set_font("Arial", size=12)
                pdf.cell(200, 10, txt=f"Stock Total : {int(df['Stock_Actuel'].sum())} unités", ln=True)
                pdf.cell(200, 10, txt=f"Valeur Totale : {int(df['Valeur_Stock'].sum())} MAD", ln=True)
                pdf.cell(200, 10, txt=f"Consommation Journalière Totale : {round(df['Consommation_Journaliere'].sum(), 1)}", ln=True)
                pdf.ln(10)
                
                # Alertes Rupture
                pdf.set_font("Arial", 'B', 12)
                pdf.cell(200, 10, txt="Alertes Stock Faible (< 10 unités) :", ln=True)
                pdf.set_font("Arial", size=10)
                
                low_stock = df[df["Stock_Actuel"] < 10]
                if not low_stock.empty:
                    for i, row in low_stock.iterrows():
                        pdf.cell(200, 8, txt=f"- {row['Produit']} (Stock: {row['Stock_Actuel']}, Conso/j: {row['Consommation_Journaliere']})", ln=True)
                else:
                    pdf.cell(200, 8, txt="Aucun produit en rupture critique.", ln=True)
                
                pdf.ln(10)
                
                # Tableau Détails Complet
                pdf.set_font("Arial", 'B', 12)
                pdf.cell(200, 10, txt="Détail des Stocks :", ln=True)
                pdf.set_font("Arial", size=10)
                
                # En-têtes du tableau
                pdf.set_fill_color(200, 220, 255)
                pdf.cell(60, 10, txt="Produit", border=1, fill=True)
                pdf.cell(40, 10, txt="Catégorie", border=1, fill=True)
                pdf.cell(30, 10, txt="Stock", border=1, fill=True)
                pdf.cell(30, 10, txt="Prix (MAD)", border=1, fill=True)
                pdf.cell(30, 10, txt="Conso/j", border=1, ln=True, fill=True)
                
                # Lignes du tableau
                pdf.set_font("Arial", size=9)
                for i, row in df.iterrows():
                    pdf.cell(60, 10, txt=str(row['Produit'])[:25], border=1) # Tronquer si trop long
                    pdf.cell(40, 10, txt=str(row['Categorie'])[:15], border=1)
                    pdf.cell(30, 10, txt=str(row['Stock_Actuel']), border=1)
                    pdf.cell(30, 10, txt=str(row['Prix_Unitaire']), border=1)
                    pdf.cell(30, 10, txt=str(row['Consommation_Journaliere']), border=1, ln=True)
                
                # Sauvegarde temporaire
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                    pdf.output(tmp_file.name)
                    with open(tmp_file.name, "rb") as f:
                        pdf_data = f.read()
                        
                st.download_button(label="📄 Cliquez ici pour récupérer le PDF", data=pdf_data, file_name="rapport_stock.pdf", mime="application/pdf")
            except Exception as e:
                st.error(f"Erreur lors de la génération du PDF : {e}")

    # --- HISTORIQUE ---
    elif page == "📜 Historique":
        st.title("📜 Historique des Commandes et Mouvements")
        
        df_hist = load_history()
        
        if not df_hist.empty:
            # Filtres
            col_search, col_filter = st.columns([2, 1])
            search_term = col_search.text_input("🔍 Rechercher (Produit, Action...)")
            
            if search_term:
                df_hist = df_hist[
                    df_hist["Produit"].str.contains(search_term, case=False, na=False) | 
                    df_hist["Action"].str.contains(search_term, case=False, na=False)
                ]
            
            # Styliser le tableau
            st.dataframe(
                df_hist.sort_values("Date", ascending=False), 
                use_container_width=True,
                hide_index=True
            )
            
            if st.button("🗑️ Effacer l'historique"):
                if os.path.exists(HISTORY_PATH):
                    os.remove(HISTORY_PATH)
                    st.success("Historique effacé !")
                    st.rerun()
        else:
            st.info("Aucun historique disponible pour le moment.")

    # --- PRODUITS (AVEC BOUTONS) ---
    elif page == "🖥️ Produits":
        st.title("🖥️ Catalogue Interactif")

        # Initialisation de l'état du produit sélectionné pour la modale
        if "dialog_product_idx" not in st.session_state:
            st.session_state.dialog_product_idx = None

        @st.dialog("🔍 Gestion du Produit")
        def show_details(idx, p):
            edit_key = f"edit_mode_{idx}"
            if edit_key not in st.session_state:
                st.session_state[edit_key] = False

            if not st.session_state[edit_key]:
                # MODE LECTURE
                col_img, col_info = st.columns([1, 2])
                with col_img:
                    st.image(p["Image_URL"], use_container_width=True)
                with col_info:
                    st.markdown(f"## {p['Produit']}")
                    st.write(f"**Catégorie :** {p['Categorie']}")
                    st.write(f"**Stock :** {p['Stock_Actuel']} unités")
                    st.markdown(f"### {p['Prix_Unitaire']} MAD")
                    st.write(f"**Description :** {p['Description']}")
                
                st.markdown("---")
                c_mod, c_del, c_close = st.columns(3)
                if c_mod.button("✏️ Modifier"):
                    st.session_state[edit_key] = True
                    st.rerun()
                
                if c_del.button("🗑️ Supprimer", type="primary"):
                    # Suppression
                    new_df = df.drop(idx)
                    new_df.to_csv(CSV_PATH, index=False)
                    st.cache_data.clear()
                    st.session_state.dialog_product_idx = None # Fermer la modale
                    st.success("Produit supprimé !")
                    st.rerun()
                    
                if c_close.button("Fermer"):
                    st.session_state.dialog_product_idx = None
                    st.rerun()

            else:
                # MODE ÉDITION
                st.subheader("✏️ Mode Édition")
                new_name = st.text_input("Nom", value=p["Produit"])
                new_cat = st.text_input("Catégorie", value=p["Categorie"])
                new_price = st.number_input("Prix", value=float(p["Prix_Unitaire"]))
                new_stock = st.number_input("Stock", value=int(p["Stock_Actuel"]))
                new_desc = st.text_area("Description", value=p["Description"])
                new_img = st.text_input("Image URL", value=p["Image_URL"])
                
                c_save, c_cancel = st.columns(2)
                if c_save.button("💾 Enregistrer"):
                    df.at[idx, "Produit"] = new_name
                    df.at[idx, "Categorie"] = new_cat
                    df.at[idx, "Prix_Unitaire"] = new_price
                    df.at[idx, "Stock_Actuel"] = new_stock
                    df.at[idx, "Description"] = new_desc
                    df.at[idx, "Image_URL"] = new_img
                    df.to_csv(CSV_PATH, index=False)
                    st.cache_data.clear()
                    st.session_state[edit_key] = False
                    st.session_state.dialog_product_idx = None # Fermer après enregistrement (ou garder ouvert ?)
                    st.success("Modifications enregistrées !")
                    st.rerun()
                
                if c_cancel.button("❌ Annuler"):
                    st.session_state[edit_key] = False
                    st.rerun()

        # Affichage Grille
        cols = st.columns(4)
        for i, row in df.iterrows():
            with cols[i % 4]:
                st.markdown("<div class='card'>", unsafe_allow_html=True)
                st.image(row["Image_URL"], use_container_width=True)
                # Bouton stylisé avec le nom du produit
                if st.button(row["Produit"], key=f"btn_{i}", use_container_width=True):
                    st.session_state.dialog_product_idx = i
                    st.rerun()
                st.markdown(f"💰 {row['Prix_Unitaire']} MAD")
                st.markdown("</div>", unsafe_allow_html=True)

        # Réouverture automatique de la modale si un produit est actif
        if st.session_state.dialog_product_idx is not None:
            # Vérifier si l'index existe encore (cas suppression)
            if st.session_state.dialog_product_idx in df.index:
                show_details(st.session_state.dialog_product_idx, df.loc[st.session_state.dialog_product_idx])
            else:
                st.session_state.dialog_product_idx = None
                st.rerun()

    # --- VENTES ---
    elif page == "💰 Ventes":
        st.title("💰 Enregistrer une Vente")
        
        # Sélection du produit
        product_list = df["Produit"].tolist()
        if not product_list:
            st.warning("Ajoutez des produits avant de faire une vente.")
        else:
            selected_product_name = st.selectbox("Produit vendu", product_list)
            
            # Récupérer les infos du produit
            # On utilise un masque pour trouver la ligne
            prod_row = df[df["Produit"] == selected_product_name].iloc[0]
            prod_idx = df.index[df["Produit"] == selected_product_name][0]
            
            current_stock = int(prod_row["Stock_Actuel"])
            price = float(prod_row["Prix_Unitaire"])
            
            st.info(f"Stock disponible : **{current_stock}** | Prix Unitaire : **{price} MAD**")
            
            with st.form("sales_form"):
                qty = st.number_input("Quantité vendue", min_value=1, max_value=current_stock, value=1, step=1)
                
                # Calcul dynamique du total (approximatif ici car form ne refresh pas à chaque keystroke sans rerun)
                # On l'affiche après validation ou on utilise un st.empty si on voulait du dynamique pur, 
                # mais le standard st.form est plus propre pour la soumission.
                
                submitted = st.form_submit_button("✅ Valider la Vente")
                
                if submitted:
                    if qty > current_stock:
                        st.error("Stock insuffisant !")
                    else:
                        # 1. Mise à jour du stock
                        df.at[prod_idx, "Stock_Actuel"] = current_stock - qty
                        df.to_csv(CSV_PATH, index=False)
                        st.cache_data.clear() # Recharger les données
                        
                        # 2. Enregistrement de la vente
                        total_sale = qty * price
                        from datetime import datetime
                        sale_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        
                        new_sale = pd.DataFrame([{
                            "Date": sale_date,
                            "Produit": selected_product_name,
                            "Quantite": qty,
                            "Prix_Unit": price,
                            "Total": total_sale
                        }])
                        
                        # Gestion du fichier sales.csv (création si inexistant)
                        if os.path.exists(SALES_CSV_PATH):
                            new_sale.to_csv(SALES_CSV_PATH, mode='a', header=False, index=False)
                        else:
                            new_sale.to_csv(SALES_CSV_PATH, mode='w', header=True, index=False)
                            
                        st.success(f"Vente enregistrée ! Total : {total_sale} MAD")
                        st.balloons()
                        # On force le rerun pour mettre à jour le stock affiché
                        # st.rerun() # Attention, dans un form_submit, rerun peut parfois être tricky, mais ici c'est ok.
            
            # Affichage de l'historique récent des ventes
            st.markdown("---")
            st.subheader("📜 Dernières Ventes")
            if os.path.exists(SALES_CSV_PATH):
                try:
                    sales_df = pd.read_csv(SALES_CSV_PATH)
                    # On affiche les 10 dernières ventes (inverser l'ordre)
                    st.dataframe(sales_df.iloc[::-1].head(10), use_container_width=True)
                except Exception as e:
                    st.error(f"Erreur lecture historique : {e}")
            else:
                st.info("Aucune vente enregistrée pour le moment.")

    # --- PRÉVISIONS ---
    elif page == "📈 Prévision":
        st.title("📈 Prévisions et Analyse des Stocks")
        
        # Calcul des jours restants avant rupture
        # On évite la division par 0
        df["Jours_Restants"] = df.apply(lambda x: x["Stock_Actuel"] / x["Consommation_Journaliere"] if x["Consommation_Journaliere"] > 0 else 999, axis=1)
        
        # Alerte Rupture
        rupture_risk = df[df["Jours_Restants"] < 7]
        
        if not rupture_risk.empty:
            st.warning(f"⚠️ {len(rupture_risk)} produits risquent la rupture de stock dans moins de 7 jours !")
            st.dataframe(rupture_risk[["Produit", "Stock_Actuel", "Consommation_Journaliere", "Jours_Restants"]], use_container_width=True)
        else:
            st.success("✅ Aucun risque de rupture imminent (stock > 7 jours pour tous les produits).")

        # Bouton d'envoi d'alerte Email manuel (pour test ou validation)
        if not rupture_risk.empty:
            if st.button("📧 Envoyer une alerte par Email à l'Admin"):
                # Préparation des données pour l'email
                danger_list = []
                for _, row in rupture_risk.iterrows():
                    danger_list.append({
                        "Produit": row["Produit"], 
                        "Stock_Actuel": row["Stock_Actuel"], 
                        "Jours_Restants": row["Jours_Restants"]
                    })
                
                result = send_alert_email(danger_list)
                if result is True:
                    st.success(f"Email envoyé avec succès à {EMAIL_RECEIVER} !")
                else:
                    st.error(f"Erreur lors de l'envoi de l'email : {result}")
                    st.info("💡 Vérifiez les configurations SMTP (Email, Mot de passe) dans le code (lignes ~15-20).")

        col_p1, col_p2 = st.columns(2)
        
        with col_p1:
            st.subheader("Jours de Stock Restants")
            # Bar chart des jours restants (limité aux produits ayant une conso)
            df_active = df[df["Consommation_Journaliere"] > 0].sort_values("Jours_Restants")
            fig_prev = px.bar(df_active, x="Produit", y="Jours_Restants", 
                              color="Jours_Restants",
                              color_continuous_scale="RdYlGn", # Rouge (danger) à Vert (ok)
                              title="Jours avant rupture")
            fig_prev.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="white")
            st.plotly_chart(fig_prev, use_container_width=True)
            
        with col_p2:
            st.subheader("Projection Stock (30 prochains jours)")
            # Line chart simulé pour un produit séléctionné
            produits = df["Produit"].unique()
            selected_prod = st.selectbox("Sélectionner un produit pour voir la projection", produits)
            
            p_data = df[df["Produit"] == selected_prod].iloc[0]
            current_stock = p_data["Stock_Actuel"]
            conso = p_data["Consommation_Journaliere"]
            
            days = list(range(1, 31))
            projected_stock = [max(0, current_stock - (conso * d)) for d in days]
            
            fig_proj = go.Figure()
            fig_proj.add_trace(go.Scatter(x=days, y=projected_stock, mode='lines+markers', name="Stock projeté", line=dict(color='#f72585', width=3)))
            fig_proj.add_hline(y=0, line_dash="dash", line_color="red", annotation_text="Rupture")
            fig_proj.update_layout(title=f"Projection pour {selected_prod}", xaxis_title="Jours", yaxis_title="Stock Prévisionnel",
                                   paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="white")
            st.plotly_chart(fig_proj, use_container_width=True)

        # --- NOUVEAU : Prévision des Ventes ---
        st.markdown("---")
        st.subheader("📈 Prévision des Ventes (Basé sur l'historique)")
        
        if os.path.exists(SALES_CSV_PATH):
            try:
                sales_df = pd.read_csv(SALES_CSV_PATH)
                if not sales_df.empty:
                    # Conversion Date
                    sales_df["Date"] = pd.to_datetime(sales_df["Date"])
                    # Group by Date (Jour)
                    sales_by_date = sales_df.groupby(sales_df["Date"].dt.date)["Quantite"].sum().reset_index()
                    sales_by_date.columns = ["Date", "Nombre de ventes"]
                    
                    fig_sales = px.bar(sales_by_date, x="Date", y="Nombre de ventes", title="Moyenne de ventes par Jour", text_auto=True)
                    fig_sales.update_traces(marker_color="#4cc9f0")
                    fig_sales.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="white")
                    st.plotly_chart(fig_sales, use_container_width=True)
                else:
                    st.info("Pas assez de données de vente pour afficher les prévisions.")
            except Exception as e:
                st.error(f"Erreur chargement ventes : {e}")
        else:
            st.info("Aucune vente enregistrée.")

    # --- AJOUTER ---
    elif page == "➕ Ajouter":
        st.title("➕ Ajouter un Produit")
        # Choix de la catégorie (Hors Formulaire pour interactivité)
        existing_cats = list(df["Categorie"].unique()) if not df.empty else []
        existing_cats.append("Nouvelle Catégorie...")
        cat_selection = st.selectbox("Catégorie", existing_cats)
            
        final_cat = cat_selection
        if cat_selection == "Nouvelle Catégorie...":
            final_cat = st.text_input("Saisir le nom de la nouvelle catégorie")

        with st.form("add_form"):
            name = st.text_input("Nom")
            pr = st.number_input("Prix", min_value=0.0)
            stk = st.number_input("Stock", min_value=0)
            con = st.number_input("Conso journalière", min_value=0.0)
            img = st.text_input("URL Image")
            desc = st.text_area("Description")
            if st.form_submit_button("VALIDER L'AJOUT"):
                new_row = pd.DataFrame([{
                    "Produit":name, 
                    "Categorie":final_cat, 
                    "Prix_Unitaire":pr, 
                    "Stock_Actuel":stk, 
                    "Consommation_Journaliere":con, 
                    "Image_URL":img, 
                    "Description":desc
                }])
                df = pd.concat([df, new_row], ignore_index=True)
                df.to_csv(CSV_PATH, index=False)
                
                # Log l'ajout
                log_history("Ajout Produit", name, stk)
                
                st.success("Produit ajouté !")
                st.cache_data.clear()