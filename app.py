import streamlit as pd_ui
import streamlit as st

from magazyn import generuj_towary, przyjecie, towary_ponizej_progu, wydanie

st.set_page_config(page_title="Magazyn – Etap 1", layout="centered")

st.title("System magazynowy (Etap 1 – pamięć RAM)")
st.caption("Dane utrzymywane wyłącznie w pamięci sesji – brak zapisu do pliku i bazy danych.")

# Inicjalizacja danych tylko raz na początku sesji użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

with st.form("formularz_operacji", clear_on_submit=False):
    towar = st.text_input("Towar", placeholder="np. Paleta drewniana EUR")
    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    operacja = st.selectbox("Przyjęcie / Wydanie", options=["Przyjęcie", "Wydanie"])
    zatwierdz = st.form_submit_button("Zatwierdź operację")

if zatwierdz:
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.success(f"Przyjęto {int(ilosc)} szt. towaru '{towar.strip()}'.")
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.success(f"Wydano {int(ilosc)} szt. towaru '{towar.strip()}'.")
    except ValueError as blad:
        st.error(str(blad))

st.subheader("Aktualny stan magazynu")
st.dataframe(st.session_state["towary"], use_container_width=True, hide_index=True)

niski_stan = towary_ponizej_progu(st.session_state["towary"], prog=5)
st.subheader("Towary wymagające uzupełnienia (stan do 5 szt.)")
if niski_stan.empty:
    st.info("Brak towarów na niskim stanie.")
else:
    st.dataframe(niski_stan, use_container_width=True, hide_index=True)
