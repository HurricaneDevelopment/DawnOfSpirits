# Az országok adatai: személyiség, gépi viselkedés, kezdő egységek, történelmi út, fókuszok.

HONAP = ["január", "február", "március", "április", "május", "június", "július", "augusztus",
         "szeptember", "október", "november", "december"]
ROVID_HO = ["jan.", "febr.", "márc.", "ápr.", "máj.", "jún.", "júl.", "aug.", "szept.", "okt.", "nov.", "dec."]
UTOLSO_KOR = 113  # 1945. május


def datum(kor, rovid=False):
    """A kör sorszámából dátum: 1 = 1936. január, 113 = 1945. május."""
    ev, ho = 1936 + (kor - 1) // 12, (kor - 1) % 12
    return f"{ev}. {ROVID_HO[ho] if rovid else HONAP[ho]}"

NAGY = {
    "DE": dict(
        nev="Németország", szin="#5f6670", csapat="Tengely", ikon="tank",
        szemely="A Hódító",
        leiras="Türelmetlen és gyors. Hisz abban, hogy a háborút az első csapásokkal kell megnyerni, mielőtt az ellenfelek felkészülnek.",
        gep="Támad, ha az ereje <b>legalább akkora</b>, mint a védőé. Mindig a ⭐ vagy 🏭 célpontot választja.",
        lista="harckocsi → gyalogság → gyalogság → repülő → tengeralattjáró",
        kezdo="8 💰 · 2 🛢️",
        egysegek=[("Berlin", "2 gyalogság, 1 harckocsi, 1 repülő"), ("Ruhr", "2 gyalogság"),
                  ("München, Hamburg, Königsberg", "1-1 gyalogság"), ("Északi-tenger", "1 romboló")],
        ut=[(10, 'Fókusz: Négyéves terv'), (27, '<b>Anschluss:</b> Ausztria (Bécs) békésen német lesz'), (33, '<b>München:</b> Csehszlovákia elveszíti az erődjét'), (39, 'Megszállja Prágát (Csehország)'), (45, 'Megtámadja <b>Lengyelországot</b>'), (52, 'Megtámadja Dániát és Norvégiát'), (53, 'Megtámadja Hollandiát, Belgiumot és <b>Franciaországot</b>'), (56, 'Légi csata Anglia felett (London bombázása)'), (62, 'Rommel Afrikába megy'), (64, 'Megtámadja Jugoszláviát és Görögországot'), (66, '<b>Barbarossa:</b> megtámadja a Szovjetuniót'), (78, 'Támadás a Kaukázus olajáért'), (80, 'Sztálingrád ostroma'), (91, 'Kurszk'), (93, 'Megszállja Észak-Olaszországot'), (99, 'Megszállja Magyarországot')],
    ),
    "IT": dict(
        nev="Olaszország", szin="#6f8a2e", csapat="Tengely", ikon="anchor",
        szemely="A Szerencsevadász",
        leiras="Nagy álmai vannak egy új Római Birodalomról, de nem szeret kockáztatni. Akkor csatlakozik, amikor már látja, ki nyer.",
        gep="Csak akkor támad, ha <b>kétszer olyan erős</b>, mint a védő. Ha veszít egy csatát, a következő 2 körben nem támad.",
        lista="gyalogság → gyalogság → harckocsi → romboló",
        kezdo="6 💰 · 1 🛢️",
        egysegek=[("Róma", "2 gyalogság, 1 repülő"), ("Milánó", "2 gyalogság"),
                  ("Nápoly, Szicília, Szardínia, Tripoli, Bengázi", "1-1 gyalogság"), ("Közép-Mediterrán", "1 csatahajó, 1 romboló")],
        ut=[(10, 'Tengely Berlinnel'), (40, 'Elfoglalja <b>Albániát</b>'), (54, 'Hadat üzen Nagy-Britanniának és Franciaországnak'), (57, 'Megtámadja <b>Egyiptomot</b>'), (58, 'Megtámadja <b>Görögországot</b>'), (62, 'Német segítséget kér Afrikában'), (89, 'Elveszíti Tuniszt és Afrikát'), (93, '<b>Kapitulál</b>, ha a Szövetségesek Szicíliában vannak')],
    ),
    "UK": dict(
        nev="Nagy-Britannia", szin="#b8862f", csapat="Szövetségesek", ikon="ship",
        szemely="A Kitartó Oroszlán",
        leiras="Lassan kezd, és sokáig próbálja elkerülni a háborút. De ha egyszer belekezd, sosem adja fel, és a tenger az övé.",
        gep="1942-ig (73. kör) csak védekezik. Utána akkor támad, ha <b>másfélszer erősebb</b>. A flottája mindig a konvojokat védi.",
        lista="romboló → gyalogság → repülő → gyalogság → csatahajó",
        kezdo="8 💰 · 2 🛢️",
        egysegek=[("London", "2 gyalogság, 1 repülő, 1 erőd"), ("Skócia", "1 gyalogság"), ("Gibraltár", "1 gyalogság, 1 erőd"),
                  ("Egyiptom", "2 gyalogság"), ("Közel-Kelet, Bagdad, Málta", "1-1 gyalogság"), ("Északi-tenger", "1 csatahajó"),
                  ("La Manche", "1 romboló, 1 szállító"), ("Kelet-Mediterrán", "1 csatahajó")],
        ut=[(14, 'Fókusz: Újrafegyverkezés'), (39, 'Garanciát ad Lengyelországnak'), (45, 'Hadat üzen Németországnak'), (52, 'Csapatokat küld Norvégiába'), (55, 'Angliai csata: védekezik Londonban'), (63, 'Amerika segít: <b>kölcsönbérlet</b>'), (82, 'El Alamein'), (83, 'Partraszállás Algírban'), (91, 'Partraszállás Szicíliában'), (102, '<b>D-nap:</b> partraszállás Franciaországban')],
    ),
    "FR": dict(
        nev="Franciaország", szin="#2f63b0", csapat="Szövetségesek", ikon="building-castle",
        szemely="A Maginot-vonal",
        leiras="Emlékszik az első világháború szörnyű veszteségeire. Erődöket épít, és bízik abban, hogy azok megvédik.",
        gep="<b>Soha nem támad</b>, csak védekezik. Az új egységeket a német határhoz teszi.",
        lista="erőd (ha a határon nincs) → gyalogság → gyalogság → harckocsi",
        kezdo="6 💰 · 1 🛢️",
        egysegek=[("Párizs", "3 gyalogság, 1 harckocsi, 1 erőd"), ("Lyon", "1 gyalogság, 1 erőd"),
                  ("Brest, Bordeaux, Marseille", "1-1 gyalogság"), ("Algír, Tunisz, Marokkó", "1-1 gyalogság"),
                  ("Nyugat-Mediterrán", "1 csatahajó, 1 romboló")],
        ut=[(1, 'Fókusz: Maginot-vonal'), (45, 'Hadat üzen Németországnak'), (54, 'Ha Párizs elesik: <b>Vichy</b>, a maradék francia terület semleges lesz'), (83, 'Algír és Tunisz a Szövetségesekhez áll'), (104, 'Párizs felszabadul, Franciaország újra harcol')],
    ),
    "SU": dict(
        nev="Szovjetunió", szin="#b0302f", csapat="Szövetségesek", ikon="users",
        szemely="Az Ébredő Medve",
        leiras="Óriási, de lassú. Nem bízik senkiben. Amíg nem bántják, csak figyel, de ha megtámadják, hatalmas erővel üt vissza. Tervgazdaság: bevételkor csak a bevétele kétharmadát kapja meg (lefelé kerekítve), és körönként legfeljebb 10 új egységet tehet le. Egy területen legfeljebb 30 gépi szovjet gyalogság állhat.",
        gep="1941 júniusáig (66. kör) csak a történelmi úton támad. Ha megtámadták, másfélszeres erővel támad, 1942 novemberétől (83. kör) pedig már egyenlő erővel is.",
        lista="gyalogság → gyalogság → gyalogság → harckocsi (1942-től: harckocsi → gyalogság → harckocsi → repülő)",
        kezdo="8 💰 · 3 🛢️",
        egysegek=[("Moszkva", "3 gyalogság, 1 harckocsi"), ("Leningrád, Minszk", "2-2 gyalogság"), ("Kijev", "2 gyalogság, 1 harckocsi"),
                  ("Minden más szovjet terület", "1-1 gyalogság"), ("Balti-tenger, Fekete-tenger", "1-1 romboló")],
        ut=[(18, '<b>Nagy tisztogatás</b> (gépnél MINDIG lefut): a 18. körben elveszíti a gyalogsága negyedét (lefelé kerekítve), a 36. körig nem vehet harckocsit, az 55. körig az első csatakörben −1 támadás (meggyengült tisztikar)'), (44, 'Megnemtámadási szerződés Németországgal'), (47, 'Megtámadja <b>Finnországot</b>'), (51, 'Béke Finnországgal'), (54, 'Annektálja a <b>Balti államokat</b>'), (66, 'Megtámadják; a gyárak keletre költöznek'), (83, '<b>Sztálingrád:</b> nagy ellentámadás'), (102, '<b>Bagration:</b> nagy támadás nyugat felé'), (112, '<b>Berlin</b> ostroma')],
    ),
}

# kis országok: kód, név, személyiség, különleges szabály, egységek, történelmi út
KICSI = [
    ("AT", "Ausztria", "A Habozó", "Nem harcol: az Anschlusskor az egységei német egységekre cserélődnek.", "Bécs: 1 gyalogság", [(27, 'Anschluss: Németországé lesz')]),
    ("CS", "Csehszlovákia", "Az Erődök Népe", "Erős erődje van a hegyekben, de egyedül nem mer harcolni.", "Prága: 3 gyalogság, 1 erőd", [(33, 'München: elveszíti az erődöt'), (39, 'Németország megszállja, harc nélkül')]),
    ("PL", "Lengyelország", "A Bátor Lovas", "Sosem adja meg magát: Varsó gyalogsága az első csatakörben 3-mal védekezik.", "Varsó: 3 gyalogság, 1 harckocsi · Krakkó: 2 gyalogság", [(39, 'Brit garanciát kap'), (45, 'Németország megtámadja')]),
    ("HU", "Magyarország", "Az Elveszett Földek Keresője", "Vissza akarja szerezni a régi területeit, ezért a Tengelyhez csatlakozik.", "Budapest: 2 gyalogság", [(59, 'Csatlakozik a Tengelyhez (német lesz)'), (66, 'Harcol a Szovjetunió ellen'), (99, 'Németország megszállja')]),
    ("RO", "Románia", "Az Olaj Őrzője", "Ploiești olaja miatt mindenki meg akarja szerezni.", "Ploiești: 2 gyalogság", [(59, 'Csatlakozik a Tengelyhez (német lesz)'), (104, 'Átáll a Szövetségesekhez (szovjet lesz)')]),
    ("BG", "Bulgária", "Az Óvatos", "Csatlakozik a Tengelyhez, de a Szovjetuniót sosem támadja meg.", "Szófia: 1 gyalogság", [(63, 'Csatlakozik a Tengelyhez'), (105, 'Kilép a háborúból (szovjet lesz)')]),
    ("YU", "Jugoszlávia", "A Dacos", "Partizánok: ha elfoglalják, a következő körben 1 semleges gyalogság újra megjelenik (egyszer).", "Belgrád: 2 gyalogság", [(64, 'Puccs után Németország megtámadja')]),
    ("GR", "Görögország", "A Hegyi Harcos", "A hegyekben erős: az első csatakörben minden védője +1-et kap.", "Athén: 2 gyalogság · Kréta: 1 gyalogság", [(58, 'Olaszország megtámadja'), (64, 'Németország is megtámadja')]),
    ("AL", "Albánia", "A Kis Király", "Nagyon gyenge, nem tud sokáig ellenállni.", "Albánia: 1 gyalogság", [(40, 'Olaszország elfoglalja')]),
    ("FI", "Finnország", "A Téli Farkas", "Télen (novembertől februárig) a gyalogsága 3-mal védekezik.", "Helsinki: 3 gyalogság", [(47, 'Téli háború: a Szovjetunió megtámadja'), (51, 'Béke'), (66, 'Németország oldalán harcol'), (105, 'Kilép a háborúból')]),
    ("BA", "Balti államok", "A Két Malom Között", "Kicsi és két óriás között fekszik. Nem tud ellenállni.", "Riga: 1 gyalogság", [(54, 'A Szovjetunió annektálja')]),
    ("BE", "Belgium", "A Semleges Erőd", "Erős erődje van (Eben-Emael), de a németek ejtőernyősei kijátsszák: az erőd csak 1-gyel véd.", "Brüsszel: 2 gyalogság, 1 erőd", [(53, 'Németország megtámadja')]),
    ("NL", "Hollandia", "A Kereskedő", "Semleges szeretne maradni, sok a víz és a csatorna.", "Amszterdam: 1 gyalogság", [(53, 'Németország megtámadja')]),
    ("DK", "Dánia", "A Csendes", "Nem harcol: egyetlen nap alatt megadja magát.", "Koppenhága: 1 gyalogság", [(52, 'Németország megszállja, harc nélkül')]),
    ("NO", "Norvégia", "Az Északi Kapu", "Narvikon át jön a svéd vasérc. A britek segítenek neki.", "Oslo: 1 gyalogság · Narvik: 1 gyalogság", [(52, 'Németország megtámadja; a britek segítenek')]),
    ("ES", "Spanyolország", "A Megfáradt", "Polgárháború után kimerült, <b>sosem lép háborúba</b>. Tilos belépni.", "nincs egysége", [(7, 'Polgárháború: Nacionalisták (Sevilla) ↔ Köztársaság (Madrid, Barcelona, Bilbao); segítségkérés Berlintől, Rómától / Párizstól, Londontól, Moszkvától'), (40, 'Polgárháború vége (a Nacionalisták nyernek), semleges marad')]),
    ("SE", "Svédország", "A Vasérc-kereskedő", "Semleges. Ha Narvik és Oslo német, Németország +1 💰-t kap félévente a vasércért. Tilos belépni.", "nincs egysége", []),
    ("TR", "Törökország", "Az Őr a Szorosoknál", "Semleges, és lezárja a szorosokat: hadihajó nem mehet át a Kelet-Mediterrán és a Fekete-tenger között. Tilos belépni.", "nincs egysége", []),
]

# győzelmi feltételek solo módban (a játék végén, 1945. májusban)
GYOZELEM = {
    "DE": ("London vagy Moszkva a tiéd", "Berlin még a tiéd", "Elvesztetted Berlint"),
    "IT": ("Egyiptom és a Közel-Kelet a Tengelyé", "Róma még a tiéd", "Elvesztetted Rómát"),
    "UK": ("Berlin elesett, London a tiéd", "London a tiéd", "Elvesztetted Londont"),
    "FR": ("Párizs sosem esett el, és Berlin elesett", "Párizs a játék végén szövetséges", "Párizs a Tengelyé"),
    "SU": ("Szovjet zászló Berlinben", "Moszkva a tiéd", "Elvesztetted Moszkvát"),
}
NEHEZSEG = {"DE": "★★☆", "IT": "★★★", "UK": "★☆☆", "FR": "★★★", "SU": "★★☆"}


