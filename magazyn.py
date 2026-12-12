import random
import pandas as pd

# (nazwa, cena_jednostkowa_pln, priorytet_rotacji: 1 = częste/powszechne, 2 = średnie, 3 = rzadkie)
KATALOG_TOWAROW = [
    ("Paleta drewniana EUR", 45.0, 1),
    ("Folia stretch czarna", 28.0, 1),
    ("Taśma pakowa akrylowa", 6.5, 1),
    ("Karton klapowy 600x400", 8.0, 1),
    ("Etykieta logistyczna termiczna", 4.0, 1),
    ("Narożnik tekturowy ochronny", 2.5, 2),
    ("Wózek ręczny paletowy", 1250.0, 3),
]


def _waliduj_ilosc(n: int) -> None:
    """Sprawdza, czy liczba sztuk jest dodatnią liczbą całkowitą."""
    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        raise ValueError("Ilość (n) musi być liczbą całkowitą większą od 0.")


def _waliduj_cene(cena: float) -> float:
    """Sprawdza, czy cena jednostkowa jest nieujemną liczbą."""
    if isinstance(cena, bool) or not isinstance(cena, (int, float)) or float(cena) < 0:
        raise ValueError("Cena jednostkowa musi być liczbą większą lub równą 0.")
    return round(float(cena), 2)


def _przelicz_i_posortuj(df: pd.DataFrame) -> pd.DataFrame:
    """Przelicza wartość całkowitą i sortuje od najczęściej sprzedawanych/powszechnych do rzadkich."""
    wynik = df.copy()
    wynik["nazwa"] = wynik["nazwa"].astype(str)
    wynik["liczba"] = wynik["liczba"].astype(int)
    wynik["cena_jedn"] = wynik["cena_jedn"].astype(float).round(2)
    wynik["wartosc_calkowita"] = (wynik["liczba"] * wynik["cena_jedn"]).round(2)

    if "priorytet_rotacji" not in wynik.columns:
        wynik["priorytet_rotacji"] = 2
    wynik["priorytet_rotacji"] = wynik["priorytet_rotacji"].astype(int)

    wynik = wynik.sort_values(
        by=["priorytet_rotacji", "nazwa"],
        ascending=[True, True],
        kind="mergesort",
    ).reset_index(drop=True)
    return wynik


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje powtarzalny stan początkowy magazynu (tylko w pamięci)."""
    rng = random.Random(seed)
    wiersze = [
        {
            "nazwa": nazwa,
            "liczba": rng.randint(0, 40),
            "cena_jedn": cena,
            "wartosc_calkowita": 0.0,
            "priorytet_rotacji": priorytet,
        }
        for nazwa, cena, priorytet in KATALOG_TOWAROW
    ]
    df = pd.DataFrame(wiersze)
    return _przelicz_i_posortuj(df)


def przyjecie(
    df: pd.DataFrame,
    nazwa: str,
    n: int,
    cena_jedn: float | None = None,
    priorytet_rotacji: int = 2,
) -> pd.DataFrame:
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
        if cena_jedn is not None:
            wynik.loc[maska, "cena_jedn"] = _waliduj_cene(cena_jedn)
    else:
        cena_nowego = _waliduj_cene(10.0 if cena_jedn is None else cena_jedn)
        nowy_wiersz = pd.DataFrame(
            [
                {
                    "nazwa": nazwa_czyszczona,
                    "liczba": int(n),
                    "cena_jedn": cena_nowego,
                    "wartosc_calkowita": round(int(n) * cena_nowego, 2),
                    "priorytet_rotacji": int(priorytet_rotacji),
                }
            ]
        )
        wynik = pd.concat([wynik, nowy_wiersz], ignore_index=True)

    return _przelicz_i_posortuj(wynik)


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
    return _przelicz_i_posortuj(wynik)


def towary_ponizej_progu(df: pd.DataFrame, prog: int = 5) -> pd.DataFrame:
    """Zwraca kopię tabeli z towarami, których stan jest mniejszy lub równy podanemu progowi."""
    if isinstance(prog, bool) or not isinstance(prog, int) or prog < 0:
        raise ValueError("Próg musi być liczbą całkowitą większą lub równą 0.")
    maska = df["liczba"] <= prog
    kolumny = ["nazwa", "liczba", "cena_jedn", "wartosc_calkowita"]
    return df.loc[maska, kolumny].copy().reset_index(drop=True)
