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
    cena_jedn = st.number_input(
        "Cena jednostkowa (PLN) – dla nowego lub opcjonalna zmiana przy przyjęciu",
        min_value=0.0,
        step=0.5,
        value=10.0,
    )
    zmien_cene_istniejacego = st.checkbox(
        "Zaktualizuj cenę jednostkową dla istniejącego towaru przy przyjęciu",
        value=False,
    )
    operacja = st.selectbox("Przyjęcie / Wydanie", options=["Przyjęcie", "Wydanie"])
    zatwierdz = st.form_submit_button("Zatwierdź operację")

if zatwierdz:
    try:
        if operacja == "Przyjęcie":
            nowa_cena = float(cena_jedn) if zmien_cene_istniejacego else None
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"],
                towar,
                int(ilosc),
                cena_jedn=nowa_cena,
            )
            st.success(f"Przyjęto {int(ilosc)} szt. towaru '{towar.strip()}'.")
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.success(f"Wydano {int(ilosc)} szt. towaru '{towar.strip()}'.")
    except ValueError as blad:
        st.error(str(blad))

df_widok = st.session_state["towary"]
laczna_wartosc = float(df_widok["wartosc_calkowita"].sum())
st.metric("Łączna wartość magazynu", f"{laczna_wartosc:,.2f} PLN")

st.subheader("Aktualny stan magazynu (od najczęstszej do najrzadszej rotacji)")
etykiety_rotacji = {1: "Częsta / powszechna", 2: "Średnia", 3: "Rzadka"}
tabela_do_wyswietlenia = df_widok.assign(
    rotacja=df_widok["priorytet_rotacji"].map(etykiety_rotacji)
)[["nazwa", "rotacja", "liczba", "cena_jedn", "wartosc_calkowita"]]
st.dataframe(tabela_do_wyswietlenia, use_container_width=True, hide_index=True)

st.subheader("Wykres wartości całkowitej produktów (PLN)")
wykres_df = df_widok.set_index("nazwa")[["wartosc_calkowita"]]
st.bar_chart(wykres_df)

niski_stan = towary_ponizej_progu(df_widok, prog=5)
st.subheader("Towary wymagające uzupełnienia (stan do 5 szt.)")
if niski_stan.empty:
    st.info("Brak towarów na niskim stanie.")
else:
    st.dataframe(niski_stan, use_container_width=True, hide_index=True)
