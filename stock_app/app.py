import streamlit as st
import pandas as pd
import plotly.express as px
import database as db
import forecasting
import reporting

st.set_page_config(page_title="Stock Manager AI", layout="wide", page_icon="📊")

# Initialize database
db.init_db()

# --- Custom CSS for Styling ---
st.markdown("""
    <style>
        /* Import Google Font 'Poppins' for better readability */
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600&display=swap');

        /* Main Background - Deep Brown/Bronze */
        .stApp {
            background: linear-gradient(to bottom right, #2b1d1a, #3e2723);
            font-family: 'Poppins', sans-serif;
            color: #ffffff;
        }
        
        /* Sidebar Styling */
        section[data-testid="stSidebar"] {
            background-color: #1a100e;
        }
        
        /* General Text Visibility */
        p, label, .stMarkdown, .stText {
            font-size: 1.1rem !important;
            color: #fdfbf7 !important;
        }
        
        /* Headers - Gold & Readable */
        h1, h2, h3 {
            color: #e6c15c !important; /* Brighter Gold */
            font-family: 'Poppins', sans-serif;
            font-weight: 600;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.5);
        }

        /* Metrics Cards */
        div[data-testid="metric-container"] {
            background-color: rgba(44, 27, 24, 0.9);
            border: 1px solid #795548;
            padding: 20px;
            border-radius: 12px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        }
        div[data-testid="metric-container"]:hover {
            border-color: #d4af37;
            transform: translateY(-2px);
        }
        
        /* Metric Label & Value Visibility */
        div[data-testid="metric-container"] label {
            color: #bcaaa4 !important; /* Light Brown for labels */
        }
        div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
            color: #ffffff !important;
            font-weight: 700;
        }
        
        /* Buttons - Gold Gradient */
        .stButton>button {
            background: linear-gradient(90deg, #c5a028 0%, #e6c15c 100%);
            color: #1a100e;
            border: none;
            border-radius: 8px;
            font-weight: 600;
            font-size: 1rem;
            padding: 0.5rem 1rem;
            box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        }
        .stButton>button:hover {
            opacity: 0.95;
            color: #000000;
            box-shadow: 0 0 12px rgba(230, 193, 92, 0.6);
        }

        /* Input Fields & Selectboxes */
        .stTextInput>div>div>input, .stSelectbox>div>div>div {
            background-color: #4e342e;
            color: white;
            border-radius: 5px;
            border: 1px solid #795548;
        }
        
        /* Tables */
        .stDataFrame {
            border: 1px solid #5d4037;
            border-radius: 5px;
        }
    </style>
""", unsafe_allow_html=True)

# --- Sidebar Navigation ---
st.sidebar.title("📦 Stock Manager")
page = st.sidebar.radio("Navigation", ["Dashboard", "Inventaire", "Transactions", "Prévisions", "Rapports"])

# --- Dashboard ---
if page == "Dashboard":
    st.markdown("<h1 style='text-align: center; color: #d4af37;'>📊 Tableau de Bord</h1>", unsafe_allow_html=True)
    
    products = db.get_products()
    transactions = db.get_transactions()
    
    if not products.empty:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Produits", len(products))
        with col2:
            st.metric("Valeur du Stock", f"${(products['price'] * products['quantity']).sum():,.2f}")
        with col3:
            low_stock = products[products['quantity'] < products['min_quantity']]
            st.metric("Alerte Stock Bas", len(low_stock), delta_color="inverse")
            
        col_chart1, col_chart2 = st.columns(2)
        
        with col_chart1:
            st.markdown("### 🥧 Répartition par Catégorie")
            # Gold/Brown oriented palette
            gold_palette = ['#d4af37', '#bcaaa4', '#8d6e63', '#5d4037', '#ffecb3']
            fig_cat = px.pie(products, names='category', values='quantity', hole=0.4, 
                             color_discrete_sequence=gold_palette)
            fig_cat.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#ffecb3")
            st.plotly_chart(fig_cat, use_container_width=True)
            
        with col_chart2:
            st.markdown("### 🏆 Top Produits")
            fig_bar = px.bar(products.nlargest(10, 'quantity'), x='name', y='quantity', color='category',
                             color_discrete_sequence=px.colors.qualitative.Antique)
            fig_bar.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#ffecb3", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_bar, use_container_width=True)
            
    else:
        st.info("Aucune donnée disponible. Ajoutez des produits dans l'onglet Inventaire.")

# --- Inventory ---
elif page == "Inventaire":
    st.markdown("<h1 style='color: #d4af37;'>📦 Gestion des Stocks</h1>", unsafe_allow_html=True)
    
    # Form to add product
    with st.expander("➕ Ajouter un nouveau produit", expanded=True):
        with st.form("add_product_form"):
            col1, col2 = st.columns(2)
            name = col1.text_input("Nom du produit")
            category = col2.selectbox("Catégorie", ["Électronique", "Vêtements", "Alimentation", "Autre"])
            price = col1.number_input("Prix", min_value=0.0, step=0.01)
            quantity = col2.number_input("Quantité Initiale", min_value=0, step=1)
            min_qty = col1.number_input("Stock Minimum", min_value=1, value=5)
            
            submitted = st.form_submit_button("Ajouter")
            if submitted and name:
                db.add_product(name, category, price, quantity, min_qty)
                st.success(f"Produit '{name}' ajouté avec succès !")
                st.rerun()

    # Display Stock
    df = db.get_products()
    if not df.empty:
        st.markdown("### 📋 Liste des Produits")
        st.dataframe(df, use_container_width=True)
        
        # Quick Actions
        st.markdown("---")
        st.markdown("### ⚡ Mise à jour rapide")
        col_act1, col_act2, col_act3 = st.columns([2, 1, 1])
        selected_product = col_act1.selectbox("Choisir un produit", df['name'].tolist())
        qty_change = col_act2.number_input("Quantité", min_value=1, value=1)
        action_type = col_act3.radio("Action", ["Entrée", "Sortie"], horizontal=True)
        
        if st.button("Valider la transaction"):
            pid = df[df['name'] == selected_product].iloc[0]['id']
            type_code = "IN" if action_type == "Entrée" else "OUT"
            db.update_stock(pid, qty_change, type_code)
            st.success("Transaction enregistrée !")
            st.rerun()

# --- Transactions ---
elif page == "Transactions":
    st.markdown("<h1 style='color: #d4af37;'>📝 Historique des Transactions</h1>", unsafe_allow_html=True)
    df = db.get_transactions()
    if not df.empty:
        st.dataframe(df, use_container_width=True)
    else:
        st.info("Aucune transaction enregistrée.")

# --- Forecasting ---
elif page == "Prévisions":
    st.markdown("<h1 style='color: #d4af37;'>📈 Prévisions des Stocks</h1>", unsafe_allow_html=True)
    
    products = db.get_products()
    if not products.empty:
        selected_product_name = st.selectbox("Sélectionner un produit pour la prévision", products['name'].tolist())
        pid = products[products['name'] == selected_product_name].iloc[0]['id']
        
        days = st.slider("Jours à prévoir", 7, 90, 30)
        
        if st.button("Lancer la prévision"):
            with st.spinner("Calcul en cours..."):
                forecast_df, error = forecasting.predict_stock_needs(pid, days)
                
                if error:
                    st.error(error)
                else:
                    st.success("Prévision générée avec succès !")
                    st.dataframe(forecast_df.head(), use_container_width=True)
                    
                    fig = forecasting.plot_forecast(selected_product_name, pd.DataFrame(), forecast_df)
                    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#ffecb3", plot_bgcolor="rgba(0,0,0,0)")
                    fig.update_traces(line_color='#d4af37') # Gold line
                    st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Ajoutez des produits pour utiliser les prévisions.")

# --- Reports ---
elif page == "Rapports":
    st.markdown("<h1 style='color: #d4af37;'>📑 Exportation de Rapports</h1>", unsafe_allow_html=True)
    
    st.subheader("Télécharger les données")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Excel (Complet)")
        excel_data = reporting.export_to_excel()
        st.download_button(
            label="📥 Télécharger Excel",
            data=excel_data,
            file_name="inventaire_complet.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        
    with col2:
        st.markdown("#### PDF (Résumé)")
        pdf_path = reporting.generate_pdf_report()
        with open(pdf_path, "rb") as pdf_file:
            pdf_bytes = pdf_file.read()
            
        st.download_button(
            label="📥 Télécharger PDF",
            data=pdf_bytes,
            file_name="rapport_stock.pdf",
            mime="application/pdf"
        )
