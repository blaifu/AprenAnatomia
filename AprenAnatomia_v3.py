import streamlit as st
import pandas as pd
import random
import re
from PIL import Image, ImageDraw
from pathlib import Path
import streamlit.components.v1 as components
import base64

st.set_page_config(
    page_title="AprenAnatomia",
    page_icon="🦴",
    layout="wide"
)

# --------------------------------------------------
# CONFIG
# --------------------------------------------------


# --------------------------------------------------
# FUNCIONS
# --------------------------------------------------

@st.cache_data
def load_data():
    df = pd.read_excel('BBDD_AprenAnatomia.xlsx')

    # df = df[df["estat"] == "Validat"]

    return df


def calculate_points(hints_used):

    if hints_used == 0:
        return 3

    if hints_used == 1:
        return 2

    return 1


def get_random_card(df):

    remaining = df[
        ~df["id"].isin(
            st.session_state.used_cards
        )
    ]

    if len(remaining) == 0:
        return None

    return remaining.sample(1).iloc[0]

def image_with_marker(image_path, x, y,
                     radius=25,
                     color="red",
                     width=5):

    img = Image.open(image_path)

    w, h = img.size

    px = int(float(x) * w)
    py = int(float(y) * h)

    draw = ImageDraw.Draw(img)

    draw.ellipse(
        (
            px - radius,
            py - radius,
            px + radius,
            py + radius
        ),
        outline=color,
        width=width
    )

    return img

def image_to_base64(image_path):
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode()


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

defaults = {
    "game_started": False,
    "current_card": None,
    "current_player": 1,
    "used_cards": [],
    "show_pista1": False,
    "show_pista2": False,
    "show_answer": False,
    "player1_score": 0,
    "player2_score": 0,
    "player1_correct": 0,
    "player2_correct": 0,
    "player1_total": 0,
    "player2_total": 0,
    "ronda": 1,
    "max_rondes": 5,
    "player1_rondes": 0,
    "player2_rondes": 0,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# --------------------------------------------------
# TÍTOL
# --------------------------------------------------

# st.title("🦴 AprenAnatomia")
col1, col2 = st.columns([1,5])

with col1:
    st.image(
        "Recursos/logo_inefc.png",
        width=500
    )

with col2:
    st.title("AprenAnatomia")

# --------------------------------------------------
# INICI
# --------------------------------------------------

if not st.session_state.game_started:

    st.subheader("Configuració")

    player1 = st.text_input(
        "Jugador 1",
        value="Jugador 1"
    )

    player2 = st.text_input(
        "Jugador 2",
        value="Jugador 2"
    )
    
    st.subheader("Modalitat de joc")
    mode_joc = st.selectbox(
    "Mode de joc",
    [
        "Puntuació (5 rondes)",
        "Pràctica infinita"
    ]
)

    if st.button("▶ Iniciar partida"):

        st.session_state.player1_name = player1
        st.session_state.player2_name = player2

        st.session_state.game_started = True
        st.session_state.mode_joc = mode_joc

        st.rerun()

    st.stop()


# --------------------------------------------------
# DADES
# --------------------------------------------------
st.cache_data.clear()
df = load_data()

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.header("Filtres")

categories = st.sidebar.multiselect(
    "Categoria",
    sorted(df["categoria"].dropna().unique()),
    default=sorted(df["categoria"].dropna().unique())
)

regions = st.sidebar.multiselect(
    "Regió",
    sorted(df["regio"].dropna().unique()),
    default=sorted(df["regio"].dropna().unique())
)

tipus_preguntes = st.sidebar.multiselect(
    "Tipus pregunta",
    sorted(df["tipus_pregunta"].dropna().unique()),
    default=sorted(df["tipus_pregunta"].dropna().unique())
)

dificultats = st.sidebar.multiselect(
    "Dificultat",
    sorted(df["dificultat"].dropna().unique()),
    default=sorted(df["dificultat"].dropna().unique())
)

filtered_df = df[
    (df["categoria"].isin(categories))
    &
    (df["regio"].isin(regions))
    &
    (df["tipus_pregunta"].isin(tipus_preguntes))
    &
    (df["dificultat"].isin(dificultats))
]

# --------------------------------------------------
# ESTADÍSTIQUES
# --------------------------------------------------

st.subheader(f'Mode de joc: {st.session_state.mode_joc}')
if st.session_state.mode_joc == "Puntuació (5 rondes)":
    st.info(
        f"🎯 Ronda {st.session_state.player2_rondes}/{st.session_state.max_rondes}"
    )
col1, col2 = st.columns(2)

with col1:

    st.metric(
        st.session_state.player1_name,
        st.session_state.player1_score,
        st.session_state.player1_rondes
    )

    accuracy = 0

    if st.session_state.player1_total > 0:
        accuracy = round(
            100 *
            st.session_state.player1_correct /
            st.session_state.player1_total,
            1,
        )

    st.write(f"Precisió: {accuracy}%")

with col2:

    st.metric(
        st.session_state.player2_name,
        st.session_state.player2_score,
        st.session_state.player2_rondes
    )

    accuracy = 0

    if st.session_state.player2_total > 0:
        accuracy = round(
            100 *
            st.session_state.player2_correct /
            st.session_state.player2_total,
            1,
        )

    st.write(f"Precisió: {accuracy}%")

# --------------------------------------------------
# TORN
# --------------------------------------------------

player_name = (
    st.session_state.player1_name
    if st.session_state.current_player == 1
    else st.session_state.player2_name
)

st.info(
    f"🎯 Torn de: {player_name}"
)

#--------------------------------
#JOC PER RONDES
#--------------------------------
if (
    st.session_state.mode_joc == "Puntuació (5 rondes)"
    and
    st.session_state.player1_rondes >= st.session_state.max_rondes
    and
    st.session_state.player2_rondes >= st.session_state.max_rondes
):

    st.subheader("🏆 Final de la partida")

    p1 = st.session_state.player1_score
    p2 = st.session_state.player2_score

    st.write(
        f"{st.session_state.player1_name}: {p1} punts"
    )

    st.write(
        f"{st.session_state.player2_name}: {p2} punts"
    )

    if p1 > p2:

        st.success(
            f"Guanyador: {st.session_state.player1_name}"
        )

    elif p2 > p1:

        st.success(
            f"Guanyador: {st.session_state.player2_name}"
        )

    else:

        st.info("Empat")

    st.stop()

# --------------------------------------------------
# NOVA TARGETA
# --------------------------------------------------

if st.session_state.current_card is None:

    if st.button(
        "🎲 Nova targeta",
        use_container_width=True
    ):

        card = get_random_card(filtered_df)

        if card is None:
            st.warning(
                "No queden targetes disponibles."
            )
        else:

            st.session_state.current_card = card
            st.session_state.show_pista1 = False
            st.session_state.show_pista2 = False
            st.session_state.show_answer = False

            st.rerun()

    st.stop()

card = st.session_state.current_card

# --------------------------------------------------
# TARGETA
# --------------------------------------------------

# st.subheader(card["estructura"])

st.subheader(
    f"{card['categoria']} · "
    # f"{card['regio']} · "
    f"Dificultat: {card['dificultat']}"
)

from pathlib import Path

if pd.notna(card["recurs_pregunta"]):
    image_path = Path(
        "Recursos"
    ) / str(card["recurs_pregunta"])
    
    if image_path.exists():
        if card["tipus_pregunta"] == "localitzar":
            if image_path.exists():
                col1, col2, col3 = st.columns([1,2,1])
            
                with col2:
                    st.image(
                        str(image_path),
                        use_container_width=True
                    )
        elif card["tipus_pregunta"] == "dibuixar":

            st.subheader("✏️ Dibuixa l'estructura")
        
            img_b64 = image_to_base64(image_path)
        
            html_code = f"""
            <div style="text-align:center;">
                <canvas id="canvas"></canvas>
                <br>
                <button onclick="clearCanvas()">Esborrar dibuix</button>
            </div>
        
            <script>
        
            const canvas = document.getElementById('canvas');
            const ctx = canvas.getContext('2d');
        
            let drawing = false;
        
            const img = new Image();
        
            img.onload = function() {{
        
                const maxWidth = 900;
        
                let scale = 1;
        
                if (img.width > maxWidth) {{
                    scale = maxWidth / img.width;
                }}
        
                canvas.width = img.width * scale;
                canvas.height = img.height * scale;
        
                ctx.drawImage(
                    img,
                    0,
                    0,
                    canvas.width,
                    canvas.height
                );
            }}
        
            img.src = "data:image/png;base64,{img_b64}";
        
            canvas.addEventListener('mousedown', function(e) {{
                drawing = true;
                ctx.beginPath();
                ctx.moveTo(e.offsetX, e.offsetY);
            }});
        
            canvas.addEventListener('mousemove', function(e) {{
        
                if (!drawing) return;
        
                ctx.lineWidth = 4;
                ctx.strokeStyle = 'red';
                ctx.lineCap = 'round';
        
                ctx.lineTo(e.offsetX, e.offsetY);
                ctx.stroke();
            }});
        
            canvas.addEventListener('mouseup', function() {{
                drawing = false;
            }});
        
            canvas.addEventListener('mouseleave', function() {{
                drawing = false;
            }});
        
            function clearCanvas() {{
        
                ctx.clearRect(
                    0,
                    0,
                    canvas.width,
                    canvas.height
                );
        
                ctx.drawImage(
                    img,
                    0,
                    0,
                    canvas.width,
                    canvas.height
                );
            }}
        
            </script>
            """
        
            components.html(
                html_code,
                height=700,
                scrolling=True
            )
        
           
            
        else:

            image_to_show = Image.open(image_path)
        
            if (
                card["tipus_pregunta"]
                == "identificar_estructura"
            ):
        
                image_to_show = image_with_marker(
                    image_path,
                    card["x"],
                    card["y"]
                )
        
            col1, col2, col3 = st.columns([1,2,1])
        
            with col2:
                st.image(
                    image_to_show,
                    use_container_width=True
                )

    else:

        st.warning(
            f"No s'ha trobat: {image_path}"
        )

st.markdown("### Pregunta")

st.write(card["pregunta"])

# --------------------------------------------------
# PISTES
# --------------------------------------------------

col1, col2 = st.columns(2)

with col1:

    if st.button("💡 Pista 1"):

        st.session_state.show_pista1 = True

with col2:

    if st.button("💡 Pista 2"):

        st.session_state.show_pista2 = True

if st.session_state.show_pista1:

    st.warning(card["pista1"])

if st.session_state.show_pista2:

    st.warning(card["pista2"])

# --------------------------------------------------
# RESPOSTA
# --------------------------------------------------

if not st.session_state.show_answer:

    if st.button(
        "✅ Mostrar resposta",
        use_container_width=True
    ):

        st.session_state.show_answer = True

        st.rerun()

# --------------------------------------------------
# RESPOSTA VISUAL
# --------------------------------------------------

if st.session_state.show_answer:

    st.success(card["resposta_text"])

    if pd.notna(card["recurs_resposta"]) and card["tipus_pregunta"]!="identificar_estructura":

        image_path = (
            Path("Recursos")
            / str(card["recurs_resposta"])
        )
    
        image_to_show = Image.open(image_path)
    
        if (
            pd.notna(card["x"])
            and
            pd.notna(card["y"])
        ):
    
            image_to_show = image_with_marker(
                image_path,
                card["x"],
                card["y"]
            )
    
        col1, col2, col3 = st.columns([1,2,1])
    
        with col2:
            st.image(
                image_to_show,
                use_container_width=True
            )

    hints_used = (
        int(st.session_state.show_pista1)
        +
        int(st.session_state.show_pista2)
    )

    points = calculate_points(
        hints_used
    )

    st.divider()

    st.write(
        f"Punts possibles: **{points}**"
    )

    c1, c2 = st.columns(2)

    with c1:

        if st.button(
            "✅ Correcte",
            use_container_width=True
        ):

            player = st.session_state.current_player

            if player == 1:

                st.session_state.player1_score += points
                st.session_state.player1_correct += 1
                st.session_state.player1_total += 1
                st.session_state.player1_rondes += 1

            else:

                st.session_state.player2_score += points
                st.session_state.player2_correct += 1
                st.session_state.player2_total += 1
                st.session_state.player2_rondes +=1

            st.session_state.used_cards.append(
                card["id"]
            )

            st.session_state.current_card = None

            st.session_state.current_player = (
                2 if player == 1 else 1
            )

            st.rerun()

    with c2:

        if st.button(
            "❌ Incorrecte",
            use_container_width=True
        ):

            player = st.session_state.current_player

            if player == 1:
                st.session_state.player1_total += 1
                st.session_state.player1_rondes += 1
            else:
                st.session_state.player2_total += 1
                st.session_state.player2_rondes += 1

            st.session_state.used_cards.append(
                card["id"]
            )

            st.session_state.current_card = None

            st.session_state.current_player = (
                2 if player == 1 else 1
            )

            st.rerun()
