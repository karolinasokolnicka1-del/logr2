from __future__ import annotations

import pandas as pd
import streamlit as st

from magazyn import generuj_towary, podsumuj_ruchy, przyjecie, wydanie


def inicjalizuj_stan() -> None:
    """Inicjalizuje dane w pamięci sesji tylko przy pierwszym uruchomieniu sesji."""
    if "towary" not in st.session_state:
        st.session_state["towary"] = generuj_towary(seed=42)
    if "operacje" not in st.session_state:
        st.session_state["operacje"] = []


def koloruj_stan_magazynowy(row: pd.Series) -> list[str]:
    """Koloruje wiersze stanu magazynowego: 0 szt. na czerwono, niski stan (< 20) na żółto."""
    stan = int(row["liczba"])
    if stan == 0:
        color = "background-color: #fde2e1; color: #7f1d1d;"
    elif stan < 20:
        color = "background-color: #fef3c7; color: #78350f;"
    else:
        color = "background-color: #dcfce7; color: #14532d;"
    return [color, color]


def koloruj_ruchy(row: pd.Series) -> list[str]:
    """Koloruje tabelę podsumowania przyjęć i wydań magazynowych."""
    if "Przyjęcia" in str(row["operacja"]):
        color = "background-color: #dcfce7; color: #14532d;"
    else:
        color = "background-color: #e0f2fe; color: #0c4a6e;"
    return [color, color, color]


st.set_page_config(page_title="Magazyn odzieżowy — Etap 1", layout="wide")
st.title("Magazyn sklepu odzieżowego — gospodarka magazynowa (Etap 1)")
st.caption("Dane przechowywane wyłącznie w pamięci sesji (st.session_state), bez zapisu na dysk.")

inicjalizuj_stan()

df_towary: pd.DataFrame = st.session_state["towary"]
dostepne_nazwy: list[str] = df_towary["nazwa"].tolist()

# Formularz operacji magazynowych
with st.form("formularz_operacji", clear_on_submit=False):
    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        wybor_listy = st.selectbox("Towar z listy", options=dostepne_nazwy)
        nowa_nazwa = st.text_input(
            "Lub wpisz nazwę towaru (np. przy przyjęciu nowej pozycji)",
            placeholder="np. Płaszcz wełniany camel (M)",
        )
    with col2:
        ilosc = int(st.number_input("Ilość", min_value=1, step=1, value=1))
    with col3:
        rodzaj = st.radio("Rodzaj operacji", options=["Przyjęcie", "Wydanie"])

    zatwierdz = st.form_submit_button("Zatwierdź operację")

if zatwierdz:
    docelowy_towar = nowa_nazwa.strip() if nowa_nazwa.strip() else wybor_listy
    try:
        if rodzaj == "Przyjęcie":
            st.session_state["towary"] = przyjecie(df_towary, docelowy_towar, ilosc)
        else:
            st.session_state["towary"] = wydanie(df_towary, docelowy_towar, ilosc)

        st.session_state["operacje"].append(
            {"typ": rodzaj, "nazwa": docelowy_towar, "ilosc": ilosc}
        )
        st.success(f"Zapisano operację: {rodzaj.lower()} — {docelowy_towar} ({ilosc} szt.).")
    except ValueError as exc:
        st.error(str(exc))

# Tabela aktualnego stanu towarów pod formularzem
st.subheader("Aktualny stan magazynu")
styled_towary = (
    st.session_state["towary"]
    .style.apply(koloruj_stan_magazynowy, axis=1)
    .format({"liczba": "{:d}"})
)
st.dataframe(styled_towary, use_container_width=True, hide_index=True)

# Tabela zliczająca przyjęcia oraz wydania magazynowe
st.subheader("Zestawienie przyjęć i wydań magazynowych")
df_ruchy = podsumuj_ruchy(st.session_state["operacje"])
styled_ruchy = (
    df_ruchy.style.apply(koloruj_ruchy, axis=1)
    .format({"liczba_operacji": "{:d}", "laczna_ilosc": "{:d}"})
)
st.dataframe(styled_ruchy, use_container_width=True, hide_index=True)
