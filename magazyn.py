from __future__ import annotations

import random
import pandas as pd

TOWARY_ODZIEZOWE: list[str] = [
    "T-shirt bawełniany unisex (M)",
    "Bluza z kapturem oversize (L)",
    "Spodnie jeansowe slim fit (32/32)",
    "Kurtka przejściowa bomberka (M)",
    "Koszula flanelowa w kratę (XL)",
    "Sweter dzianinowy z wełną (S)",
    "Skarpety frotte pakiet 3-pak",
]


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje powtarzalny stan początkowy magazynu sklepu odzieżowego."""
    rng = random.Random(seed)
    dane = [
        {"nazwa": nazwa, "liczba": int(rng.randint(5, 120))}
        for nazwa in TOWARY_ODZIEZOWE
    ]
    df = pd.DataFrame(dane, columns=["nazwa", "liczba"])
    # Jawnie pilnujemy typów kolumn zgodnych z wymaganiami (pandas 3.x)
    df = df.assign(
        nazwa=df["nazwa"].astype(str),
        liczba=df["liczba"].astype(int),
    )
    return df


def _normalizuj_ilosc(n: int) -> int:
    """Sprawdza, czy ilość jest dodatnią liczbą całkowitą."""
    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        raise ValueError("Ilość musi być liczbą całkowitą większą od 0.")
    return n


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zwiększa stan towaru lub dopisuje nowy towar przez pd.concat i zwraca nowy DataFrame."""
    ilosc = _normalizuj_ilosc(n)
    nazwa_czyszczona = str(nazwa).strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.casefold() == nazwa_czyszczona.casefold()

    if maska.any():
        # Bezpieczna modyfikacja przez .loc bez przypisań łańcuchowych
        nowy_df.loc[maska, "liczba"] = nowy_df.loc[maska, "liczba"].astype(int) + ilosc
        return nowy_df

    nowy_wiersz = pd.DataFrame(
        [{"nazwa": nazwa_czyszczona, "liczba": int(ilosc)}],
        columns=["nazwa", "liczba"],
    )
    wynik = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)
    return wynik.assign(
        nazwa=wynik["nazwa"].astype(str),
        liczba=wynik["liczba"].astype(int),
    )


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zmniejsza stan towaru i zwraca nowy DataFrame; zgłasza ValueError przy braku lub niedoborze."""
    ilosc = _normalizuj_ilosc(n)
    nazwa_czyszczona = str(nazwa).strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.casefold() == nazwa_czyszczona.casefold()

    if not maska.any():
        raise ValueError(f"Towar '{nazwa_czyszczona}' nie istnieje w magazynie.")

    stan_obecny = int(nowy_df.loc[maska, "liczba"].iloc[0])
    if stan_obecny < ilosc:
        raise ValueError(
            f"Za mało towaru '{nazwa_czyszczona}': dostępnych {stan_obecny}, próba wydania {ilosc}."
        )

    # Stan może spaść maksymalnie do 0; wiersz pozostaje w tabeli
    nowy_df.loc[maska, "liczba"] = int(stan_obecny - ilosc)
    return nowy_df.assign(
        nazwa=nowy_df["nazwa"].astype(str),
        liczba=nowy_df["liczba"].astype(int),
    )


def podsumuj_ruchy(operacje: list[dict[str, object]]) -> pd.DataFrame:
    """Zlicza liczbę operacji oraz łączną ilość przyjęć i wydań magazynowych."""
    statystyki = {
        "Przyjęcie": {"liczba_operacji": 0, "laczna_ilosc": 0},
        "Wydanie": {"liczba_operacji": 0, "laczna_ilosc": 0},
    }

    for op in operacje:
        typ = str(op.get("typ", ""))
        ilosc = int(op.get("ilosc", 0))
        if typ in statystyki:
            statystyki[typ]["liczba_operacji"] += 1
            statystyki[typ]["laczna_ilosc"] += ilosc

    rows = [
        {
            "operacja": "Przyjęcia magazynowe",
            "liczba_operacji": int(statystyki["Przyjęcie"]["liczba_operacji"]),
            "laczna_ilosc": int(statystyki["Przyjęcie"]["laczna_ilosc"]),
        },
        {
            "operacja": "Wydania magazynowe",
            "liczba_operacji": int(statystyki["Wydanie"]["liczba_operacji"]),
            "laczna_ilosc": int(statystyki["Wydanie"]["laczna_ilosc"]),
        },
    ]
    return pd.DataFrame(rows, columns=["operacja", "liczba_operacji", "laczna_ilosc"])
