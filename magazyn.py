import random
import pandas as pd

def generuj_towary(seed=42):
    """
    Generuje początkowy DataFrame z przykładowymi towarami logistycznymi.
    Używa random.Random(seed) dla zapewnienia powtarzalności danych.
    """
    rng = random.Random(seed)
    towary_baza = [
        "Paleta euro",
        "Karton 3warstwowy",
        "Taśma pakowa",
        "Folia stretch",
        "Etykiety logistyczne",
        "Wypełniacz papierowy",
        "Paleta przemysłowa",
        "Karton 5warstwowy"
    ]
    
    dane = [{"nazwa": nazwa, "liczba": rng.randint(5, 40)} for nazwa in towary_baza]
    df = pd.DataFrame(dane)
    return df

def przyjecie(df, nazwa, n):
    """
    Przyjmuje towar na magazyn. Pracuje na kopii DataFrame i zwraca nowy DataFrame.
    Zwiększa stan istniejącego towaru lub dopisuje nowy przez pd.concat.
    """
    if n <= 0:
        raise ValueError("Ilość przyjęcia musi być liczbą całkowitą większą od zera.")
    
    nowy_df = df.copy()
    
    if nazwa in nowy_df["nazwa"].values:
        mask = nowy_df["nazwa"] == nazwa
        nowy_df.loc[mask, "liczba"] = nowy_df.loc[mask, "liczba"] + n
    else:
        wiersz = pd.DataFrame([{"nazwa": nazwa, "liczba": n}])
        nowy_df = pd.concat([nowy_df, wiersz], ignore_index=True)
        
    return nowy_df

def wydanie(df, nazwa, n):
    """
    Wydaje towar z magazynu. Zgłasza ValueError, gdy towaru nie ma lub jest za mało.
    Przy stanie 0 towar zostaje w tabeli. Zwraca nowy DataFrame.
    """
    if n <= 0:
        raise ValueError("Ilość wydania musi być liczbą całkowitą większą od zera.")
        
    nowy_df = df.copy()
    
    if nazwa not in nowy_df["nazwa"].values:
        raise ValueError(f"Towar '{nazwa}' nie istnieje w magazynie.")
        
    mask = nowy_df["nazwa"] == nazwa
    obecny_stan = int(nowy_df.loc[mask, "liczba"].values[0])
    
    if obecny_stan < n:
        raise ValueError(f"Za mało towaru '{nazwa}' w magazynie. Dostępne: {obecny_stan}, żądano: {n}.")
        
    nowy_df.loc[mask, "liczba"] = obecny_stan - n
    return nowy_df

def raport_niskich_stanow(df, prog=10):
    """Dodatkowa funkcja logistyczna: zwraca towary, których stan wynosi maksymalnie tyle co próg."""
    return df[df["liczba"] <= prog].reset_index(drop=True)
