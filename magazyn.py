import random
import pandas as pd

# Przykładowa lista towarów dla wariantu: magazyn opakowań i wyposażenia kompletacyjnego
KATALOG_TOWAROW = [
    "Paleta drewniana EUR",
    "Folia stretch czarna",
    "Taśma pakowa akrylowa",
    "Karton klapowy 600x400",
    "Etykieta logistyczna termiczna",
    "Narożnik tekturowy ochronny",
    "Wózek ręczny paletowy",
]


def _waliduj_ilosc(n: int) -> None:
    """Sprawdza, czy liczba sztuk jest dodatnią liczbą całkowitą."""
    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        raise ValueError("Ilość (n) musi być liczbą całkowitą większą od 0.")


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje powtarzalny stan początkowy magazynu (tylko w pamięci)."""
    rng = random.Random(seed)
    wiersze = [
        {"nazwa": nazwa, "liczba": rng.randint(0, 40)}
        for nazwa in KATALOG_TOWAROW
    ]
    df = pd.DataFrame(wiersze, columns=["nazwa", "liczba"])
    df["nazwa"] = df["nazwa"].astype(str)
    df["liczba"] = df["liczba"].astype(int)
    return df


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Rejestruje przyjęcie towaru (zwraca nowy DataFrame, nie modyfikuje wejścia)."""
    _waliduj_ilosc(n)
    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")

    wynik = df.copy()
    maska = wynik["nazwa"] == nazwa_czyszczona

    if maska.any():
        nowe_wartosci = wynik.loc[maska, "liczba"] + n
        wynik.loc[maska, "liczba"] = nowe_wartosci.astype(int)
    else:
        nowy_wiersz = pd.DataFrame(
            [{"nazwa": nazwa_czyszczona, "liczba": int(n)}],
            columns=["nazwa", "liczba"],
        )
        wynik = pd.concat([wynik, nowy_wiersz], ignore_index=True)

    wynik["nazwa"] = wynik["nazwa"].astype(str)
    wynik["liczba"] = wynik["liczba"].astype(int)
    return wynik


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Rejestruje wydanie towaru (zwraca nowy DataFrame; przy stanie 0 wiersz zostaje)."""
    _waliduj_ilosc(n)
    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")

    wynik = df.copy()
    maska = wynik["nazwa"] == nazwa_czyszczona

    if not maska.any():
        raise ValueError(f"Towar '{nazwa_czyszczona}' nie istnieje w magazynie.")

    obecny_stan = int(wynik.loc[maska, "liczba"].iloc[0])
    if n > obecny_stan:
        raise ValueError(
            f"Za mało towaru '{nazwa_czyszczona}': dostępnych {obecny_stan} szt., próba wydania {n} szt."
        )

    wynik.loc[maska, "liczba"] = int(obecny_stan - n)
    wynik["nazwa"] = wynik["nazwa"].astype(str)
    wynik["liczba"] = wynik["liczba"].astype(int)
    return wynik


def towary_ponizej_progu(df: pd.DataFrame, prog: int = 5) -> pd.DataFrame:
    """Zwraca kopię tabeli z towarami, których stan jest mniejszy lub równy podanemu progowi."""
    if isinstance(prog, bool) or not isinstance(prog, int) or prog < 0:
        raise ValueError("Próg musi być liczbą całkowitą większą lub równą 0.")
    maska = df["liczba"] <= prog
    return df.loc[maska, ["nazwa", "liczba"]].copy().reset_index(drop=True)
