# -*- coding: utf-8 -*-
"""
Created on Sun Nov 29 07:35:59 2026

@author: blaif
"""

import streamlit as st
import pandas as pd

from PIL import Image
from pathlib import Path
from streamlit_image_coordinates import streamlit_image_coordinates

st.set_page_config(
    page_title="Editor Coordenades",
    layout="wide"
)

BBDD_PATH = "BBDD_AprenAnatomia.xlsx"

@st.cache_data
def load_data():
    return pd.read_excel(BBDD_PATH)

df = load_data()

st.title("📍 Editor de coordenades")

# ---------------------------------
# FILTRES
# ---------------------------------

categoria = st.selectbox(
    "Categoria",
    sorted(df["categoria"].dropna().unique())
)

df_filtrat = df[
    df["categoria"] == categoria
]

#Només si vull introduir els nous, no per corregir
# df_filtrat = df_filtrat[df['x'].isna()]

estructura = st.selectbox(
    "Estructura",
    sorted(df_filtrat["estructura"].dropna().unique())
)

preguntes = df_filtrat[
    df_filtrat["estructura"] == estructura
]

fila = preguntes.iloc[0]

# ---------------------------------
# INFO
# ---------------------------------

st.subheader(estructura)

st.write(
    f"Coordenades actuals: "
    f"x={fila['x']} "
    f" y={fila['y']}"
)

# ---------------------------------
# IMATGE
# ---------------------------------

img_path = (
    Path("Recursos")
    / str(fila["recurs_pregunta"])
)

if not img_path.exists():

    st.error(
        f"No existeix: {img_path}"
    )

    st.stop()

img = Image.open(img_path)

st.info(
    "Fes clic sobre l'estructura correcta."
)

value = streamlit_image_coordinates(
    img,
    key="coords"
)

# ---------------------------------
# NOVES COORDENADES
# ---------------------------------

if value is not None:

    w, h = img.size

    x_rel = round(
        value["x"] / w,
        4
    )

    y_rel = round(
        value["y"] / h,
        4
    )

    st.success(
        f"Nova coordenada: "
        f"x={x_rel} "
        f" y={y_rel}"
    )

    if st.button(
        "💾 Actualitzar estructura"
    ):

        mask = (
            df["estructura"]
            == estructura
        )

        df.loc[
            mask,
            "x"
        ] = x_rel

        df.loc[
            mask,
            "y"
        ] = y_rel

        df.to_excel(
            BBDD_PATH,
            index=False
        )

        st.cache_data.clear()

        st.success(
            "Coordenades actualitzades"
        )
