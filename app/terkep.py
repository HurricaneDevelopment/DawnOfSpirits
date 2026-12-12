# A játéktábla adatai: területek, tengerek, szomszédságok.
# Vetület: a háttérkép lon -12..52, lat 30..71, 1305 x 1230 pont.

def xy(lat, lon):
    return (lon + 12) * 20.39, (71 - lat) * 30

# Tulajdonosok 1936-ban: a nagyhatalmak (DE, IT, UK, FR, SU) és a kis országok kétbetűs kódja
# jelek: g = gyár, o = olaj, b = bánya, f = farm, k = kikötő, s = győzelmi csillag, c = főváros
T = {
    "London": (51.5, -0.1, "UK", "gcs"), "Skócia": (56.4, -3.6, "UK", ""),
    "Gibraltár": (36.4, -5.4, "UK", "k"), "Egyiptom": (30.9, 29.9, "UK", "sk"),
    "Közel-Kelet": (32.6, 38.5, "UK", "o"),
    "Párizs": (48.85, 2.35, "FR", "gcs"), "Brest": (48.2, -3.4, "FR", "k"),
    "Bordeaux": (44.8, -0.6, "FR", "f"), "Lyon": (46.0, 4.85, "FR", ""),
    "Marseille": (43.6, 6.2, "FR", "k"), "Algír": (36.0, 3.0, "FR", ""),
    "Tunisz": (35.3, 9.6, "FR", ""),
    "Berlin": (52.5, 13.4, "DE", "gcs"), "Ruhr": (51.2, 7.6, "DE", "g"),
    "Hamburg": (53.6, 10.0, "DE", "k"), "München": (48.3, 11.3, "DE", ""),
    "Königsberg": (54.6, 21.0, "DE", ""), "Prága": (50.0, 14.9, "CS", "g"),
    "Bécs": (48.4, 16.1, "AT", ""), "Varsó": (52.3, 21.0, "PL", "c"),
    "Krakkó": (50.0, 20.4, "PL", "b"), "Budapest": (47.2, 19.3, "HU", "f"),
    "Ploiești": (44.9, 25.6, "RO", "os"), "Szófia": (42.7, 24.0, "BG", ""),
    "Róma": (42.2, 12.6, "IT", "gcs"), "Milánó": (45.5, 9.3, "IT", "g"),
    "Nápoly": (40.6, 15.8, "IT", "k"), "Szicília": (37.6, 14.0, "IT", "f"),
    "Albánia": (41.0, 20.0, "AL", ""), "Tripoli": (31.6, 13.5, "IT", ""),
    "Bengázi": (31.2, 21.0, "IT", ""),
    "Moszkva": (55.75, 37.6, "SU", "gcs"), "Leningrád": (59.9, 31.0, "SU", "gs"),
    "Arhangelszk": (64.0, 41.0, "SU", "k"), "Riga": (56.8, 25.0, "BA", ""),
    "Minszk": (53.9, 27.6, "SU", ""), "Szmolenszk": (54.8, 32.6, "SU", ""),
    "Kijev": (50.4, 30.5, "SU", "f"), "Harkov": (50.0, 36.3, "SU", "gb"),
    "Odessza": (47.0, 30.3, "SU", "f"), "Szevasztopol": (45.0, 34.2, "SU", "k"),
    "Sztálingrád": (48.7, 44.5, "SU", "gs"), "Majkop": (44.6, 40.4, "SU", "o"),
    "Baku": (40.9, 48.5, "SU", "o"),
    "Brüsszel": (50.6, 4.3, "BE", ""), "Amszterdam": (52.5, 5.4, "NL", ""),
    "Koppenhága": (55.9, 9.4, "DK", ""), "Oslo": (60.6, 9.8, "NO", ""),
    "Narvik": (67.6, 18.0, "NO", "b"), "Helsinki": (62.0, 26.5, "FI", ""),
    "Belgrád": (44.3, 20.6, "YU", "f"), "Athén": (38.6, 22.4, "GR", ""),
    "Írország": (53.3, -7.8, "IE", ""),
    "Lisszabon": (38.9, -8.6, "PT", "k"), "Svájc": (47.4, 7.0, "CH", ""),
    "Marokkó": (33.0, -6.5, "FR", "f"), "Bagdad": (33.3, 44.4, "UK", "o"),
    "Málta": (34.5, 15.8, "UK", "k"), "Kréta": (35.2, 24.9, "GR", ""),
    "Szardínia": (40.1, 9.0, "IT", ""), "Kazany": (55.8, 49.1, "SU", "g"),
    "Madrid": (40.4, -3.7, "ES", "gc"), "Barcelona": (41.4, 2.2, "ES", "k"),
    "Bilbao": (43.0, -3.2, "ES", "b"), "Sevilla": (37.6, -5.6, "ES", "f"), "Svédo.": (60.8, 15.6, "SE", ""),
    "Töröko.": (39.2, 33.5, "TR", ""),
}

S = {
    "Észak-Atlanti": (57.5, -10.5), "Norvég-tenger": (65.5, 4.0),
    "Barents-tenger": (69.6, 33.0), "Északi-tenger": (56.0, 3.2),
    "La Manche": (49.9, -4.8), "Vizcayai-öböl": (45.3, -6.5),
    "Dél-Atlanti": (35.5, -10.0), "Balti-tenger": (56.6, 18.4),
    "Nyugat-Mediterrán": (39.5, 5.0), "Közép-Mediterrán": (35.3, 16.5),
    "Kelet-Mediterrán": (33.7, 27.0), "Fekete-tenger": (43.4, 33.0),
}

E = """Lisszabon-Madrid Lisszabon-Sevilla Lisszabon-Dél-Atlanti
Svájc-Lyon Svájc-Milánó Svájc-München
Marokkó-Algír Marokkó-Gibraltár Marokkó-Dél-Atlanti
Bagdad-Közel-Kelet Bagdad-Töröko. Bagdad-Baku
Málta-Közép-Mediterrán Kréta-Kelet-Mediterrán Szardínia-Nyugat-Mediterrán
Kazany-Moszkva Kazany-Sztálingrád Kazany-Arhangelszk
Madrid-Bilbao Madrid-Barcelona Madrid-Sevilla Bilbao-Barcelona
Bilbao-Vizcayai-öböl Barcelona-Nyugat-Mediterrán Sevilla-Dél-Atlanti
Írország-Skócia Írország-Észak-Atlanti Írország-La Manche
London-Skócia London-La Manche London-Északi-tenger
Skócia-Észak-Atlanti Skócia-Északi-tenger Skócia-Norvég-tenger
Brest-Párizs Brest-Bordeaux Brest-La Manche Brest-Vizcayai-öböl
Párizs-Bordeaux Párizs-Lyon Párizs-Brüsszel Párizs-Ruhr Párizs-La Manche
Bordeaux-Lyon Bordeaux-Marseille Bordeaux-Bilbao Bordeaux-Barcelona Bordeaux-Vizcayai-öböl
Lyon-Marseille Lyon-Milánó Marseille-Nyugat-Mediterrán Marseille-Milánó
Sevilla-Gibraltár Gibraltár-Dél-Atlanti Gibraltár-Nyugat-Mediterrán
Algír-Tunisz Algír-Nyugat-Mediterrán Tunisz-Tripoli Tunisz-Nyugat-Mediterrán Tunisz-Közép-Mediterrán
Tripoli-Bengázi Tripoli-Közép-Mediterrán Bengázi-Egyiptom Bengázi-Közép-Mediterrán Bengázi-Kelet-Mediterrán
Egyiptom-Közel-Kelet Egyiptom-Kelet-Mediterrán Közel-Kelet-Töröko. Közel-Kelet-Kelet-Mediterrán Közel-Kelet-Baku
Töröko.-Szófia Töröko.-Kelet-Mediterrán Töröko.-Fekete-tenger
Milánó-München Milánó-Róma Milánó-Nyugat-Mediterrán
Róma-Nápoly Róma-Nyugat-Mediterrán Nápoly-Szicília Nápoly-Közép-Mediterrán
Szicília-Közép-Mediterrán Szicília-Nyugat-Mediterrán
Albánia-Belgrád Albánia-Athén Albánia-Közép-Mediterrán
Athén-Belgrád Athén-Szófia Athén-Kelet-Mediterrán
Belgrád-Szófia Belgrád-Ploiești Belgrád-Budapest
Szófia-Ploiești Szófia-Fekete-tenger
Ploiești-Budapest Ploiești-Odessza Ploiești-Fekete-tenger
Budapest-Bécs Budapest-Krakkó Bécs-München Bécs-Prága
München-Ruhr München-Berlin München-Prága
Ruhr-Amszterdam Ruhr-Brüsszel Ruhr-Hamburg Ruhr-Berlin
Hamburg-Berlin Hamburg-Amszterdam Hamburg-Koppenhága Hamburg-Északi-tenger Hamburg-Balti-tenger
Berlin-Prága Berlin-Varsó Berlin-Königsberg Berlin-Balti-tenger
Prága-Krakkó Varsó-Krakkó Varsó-Königsberg Varsó-Minszk Krakkó-Kijev
Königsberg-Riga Königsberg-Minszk Königsberg-Balti-tenger
Riga-Minszk Riga-Leningrád Riga-Balti-tenger
Leningrád-Helsinki Leningrád-Moszkva Leningrád-Szmolenszk Leningrád-Arhangelszk Leningrád-Balti-tenger
Helsinki-Narvik Helsinki-Svédo. Helsinki-Balti-tenger
Oslo-Narvik Oslo-Svédo. Oslo-Északi-tenger Narvik-Svédo. Narvik-Norvég-tenger Svédo.-Balti-tenger
Koppenhága-Északi-tenger Koppenhága-Balti-tenger
Amszterdam-Brüsszel Amszterdam-Északi-tenger Brüsszel-La Manche
Minszk-Szmolenszk Minszk-Kijev Szmolenszk-Moszkva Szmolenszk-Kijev Szmolenszk-Harkov
Moszkva-Harkov Moszkva-Sztálingrád Moszkva-Arhangelszk Arhangelszk-Barents-tenger
Kijev-Harkov Kijev-Odessza Harkov-Sztálingrád Harkov-Szevasztopol
Odessza-Szevasztopol Odessza-Fekete-tenger Szevasztopol-Fekete-tenger
Sztálingrád-Majkop Sztálingrád-Baku Majkop-Baku Majkop-Fekete-tenger
Észak-Atlanti-Norvég-tenger Észak-Atlanti-Északi-tenger Észak-Atlanti-Vizcayai-öböl Észak-Atlanti-La Manche
Norvég-tenger-Északi-tenger Norvég-tenger-Barents-tenger
Északi-tenger-La Manche Északi-tenger-Balti-tenger
La Manche-Vizcayai-öböl Vizcayai-öböl-Dél-Atlanti
Dél-Atlanti-Nyugat-Mediterrán Nyugat-Mediterrán-Közép-Mediterrán
Közép-Mediterrán-Kelet-Mediterrán Kelet-Mediterrán-Fekete-tenger"""


def edges():
    names = sorted(list(T) + list(S), key=len, reverse=True)
    out = []
    for line in E.splitlines():
        rest = line.strip()
        while rest:
            # a nevekben szóköz és kötőjel is lehet, ezért név szerint daraboljuk
            a = next(n for n in names if rest.startswith(n + "-"))
            rest = rest[len(a) + 1:]
            b = next(n for n in names if rest.startswith(n) and (len(rest) == len(n) or rest[len(n)] == " "))
            rest = rest[len(b):].lstrip()
            out.append((a, b))
    return out
