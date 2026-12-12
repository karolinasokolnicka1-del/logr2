import streamlit as st
import pandas as pd
from magazyn import generuj_towary, przyjecie, wydanie, raport_niskich_stanow

st.set_page_config(page_title="System Magazynowy - Logistyka", layout="centered")

st.title("📦 System Zarządzania Magazynem")
st.markdown("Aplikacja do obsługi przyjęć i wydń towarów (Etap 1: pamięć operacyjna).")

# Inicjalizacja danych w st.session_state (tylko raz na sesję)
if "towary" not in st.session_state:
    st.session_state.towary = generuj_towary(seed=42)

# Opcjonalny widok w pasku bocznym
st.sidebar.header("Filtry widoku")
tylko_niskie = st.sidebar.checkbox("Pokaż tylko towary niskiego stanu (≤ 10 szt.)")

st.subheader("Formularz Operacji Magazynowych")

with st.form("form_magazynowy"):
    operacja = st.selectbox("Typ operacji", ["Przyjęcie", "Wydanie"])
    
    dostepne_towary = st.session_state.towary["nazwa"].tolist()
    
    if operacja == "Przyjęcie":
        wybor_towaru = st.selectbox("Towar", options=["-- Wpisz nowy towar --"] + dostepne_towary)
        if wybor_towaru == "-- Wpisz nowy towar --":
            nazwa_towaru = st.text_input("Nazwa nowego towaru")
        else:
            nazwa_towaru = wybor_towaru
    else:
        nazwa_towaru = st.selectbox("Towar", options=dostepne_towary)
        
    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    
    zatwierdz = st.form_submit_button("Wykonaj")
    
    if zatwierdz:
        try:
            if operacja == "Przyjęcie":
                czysta_nazwa = nazwa_towaru.strip() if isinstance(nazwa_towaru, str) else ""
                if not czysta_nazwa:
                    raise ValueError("Nazwa towaru nie może być pusta.")
                st.session_state.towary = przyjecie(st.session_state.towary, czysta_nazwa, int(ilosc))
                st.success(f"Przyjęto pomyślnie: {czysta_nazwa} (+{ilosc} szt.)")
            else:
                st.session_state.towary = wydanie(st.session_state.towary, nazwa_towaru, int(ilosc))
                st.success(f"Wydano pomyślnie: {nazwa_towaru} (-{ilosc} szt.)")
            st.rerun()
        except ValueError as err:
            st.error(f"Błąd operacji: {err}")

st.divider()

st.subheader("Aktualny Stan Magazynu")

if tylko_niskie:
    wyswietlany_df = raport_niskich_stanow(st.session_state.towary, prog=10)
    st.info("Filtrowanie: Wyświetlono towary o stanie 10 lub mniej sztuk.")
else:
    wyswietlany_df = st.session_state.towary

st.dataframe(wyswietlany_df, use_container_width=True)
