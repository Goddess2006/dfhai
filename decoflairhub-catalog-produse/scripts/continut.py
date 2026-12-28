"""Conținutul editorial al catalogului: volume, capitole, texte și imagini alese.

Imaginile de interior se dau ca «<cod>-<k>» (galeria produsului, din cache/nm);
cele de exterior ca «bib:<fișier>» (biblioteca comună) sau «fat:<fișier>» (catalog-fatade).
"""

EDITIE = "Ediția 2027"
SITE = "decoflairhub.ro"

# ── Interior ─────────────────────────────────────────────────────────────────

INTERIOR = {
    "id": "interior",
    "titlu": "Interior",
    "subtitlu": "Cornișe, profile de lumină, chenare, panouri, plinte, rozete și accesorii de montaj",
    "coperta": "3004385-27",
    "spate": "3055216-2",
    "bun_venit": {
        "img": "3057686-1",
        "titlu": "Detaliul care schimbă o cameră",
        "text": [
            "Un interior bine făcut se vede în detalii: linia dintre perete și tavan, ritmul "
            "unui perete împărțit în chenare, lumina care pare să vină din arhitectură, nu dintr-o lampă.",
            "Acest volum adună profilele decorative de interior din portofoliul Deco&Flair Hub: "
            "ușoare, gata amorsate și ușor de montat. Ele aduc proporție, umbră și caracter în orice "
            "încăpere, de la un apartament nou până la o casă cu tavane înalte sau un spațiu comercial.",
            "Fiecare capitol începe cu o imagine de ambianță și câteva repere de alegere. Urmează fișele "
            "produselor, cu secțiunea tehnică, codul de comandă și dimensiunile.",
        ],
        "repere": [
            ("Ușoare", "Se manevrează de o singură persoană și se lipesc, fără dibluri."),
            ("Gata de vopsit", "Livrate amorsate, se vopsesc cu vopsea acrilică pe bază de apă."),
            ("Rezistente", "Materiale dense, rezistente la impact; multe sunt potrivite și pentru camere umede."),
        ],
    },
    "capitole": [
        {
            "id": "cornise", "titlu": "Cornișe decorative", "scurt": "Linia dintre perete și tavan",
            "categorii": ["Cornișe decorative"],
            "grupare": ("dim0", [(60, "Discrete", "până la 60 mm"), (110, "Medii", "61–110 mm"),
                                 (9999, "Ample", "peste 110 mm")]),
            "deschidere": "3000624-2", "intro_img": "3000638-7",
            "intro": [
                "Cornișa închide compoziția unei camere. Ascunde îmbinarea dintre perete și tavan, "
                "adaugă umbră și dă încăperii o proporție mai înaltă sau mai largă, după profil.",
                "Profilele discrete se potrivesc tavanelor joase și interioarelor minimaliste. "
                "Cornișele ample au nevoie de înălțime și de o arhitectură clasică.",
            ],
            "ghid": ("Cum alegi înălțimea", [
                ("Tavan până la 2,60 m", "profile până la 80 mm"),
                ("Tavan 2,60–3,00 m", "profile de 80–120 mm"),
                ("Tavan peste 3,00 m", "profile de la 120 mm"),
            ]),
            "galerii": [["3000634-2", "3000638-9", "3038579-3"], ["3000633-3", "3000609-1", "3000638-5"],
                        ["3041264-4", "3000307-2", "3003163-1"]],
        },
        {
            "id": "led", "titlu": "Lumină indirectă", "scurt": "Profile pentru bandă LED",
            "categorii": ["Profile pentru bandă LED"],
            "deschidere": "3050633-5", "intro_img": "3044366-13",
            "intro": [
                "Profilele pentru bandă LED ascund sursa de lumină și lasă să se vadă doar reflexia: "
                "pe tavan, pe perete sau la nivelul pardoselii. Lumina devine parte din arhitectură.",
                "Rezultatul este o lumină caldă și uniformă, fără puncte orbitoare, care face camera "
                "să pară mai înaltă și mai liniștită.",
            ],
            "ghid": ("Repere de montaj", [
                ("Unde", "pe tavan, pe perete sau ca plintă luminoasă"),
                ("Banda LED", "se așază în canalul profilului, fixată cu clipsuri"),
                ("Temperatura de culoare", "2700–3000 K pentru spațiile de locuit"),
            ]),
            "galerii": [["3042071-3", "3038574-4", "3041264-5"]],
        },
        {
            "id": "chenare", "titlu": "Chenare de perete", "scurt": "Ritm, proporție și umbră",
            "categorii": ["Chenare de perete"],
            "grupare": ("dim0", [(30, "Fine", "până la 30 mm"), (60, "Medii", "31–60 mm"),
                                 (9999, "Ample", "peste 60 mm")]),
            "deschidere": "3004385-37", "intro_img": "3004386-16",
            "intro": [
                "Chenarele împart peretele în câmpuri și îi dau proporție. Un singur profil, repetat cu "
                "spații egale, transformă un perete plat într-o boiserie.",
                "Pe un perete de 4 m lățime și 2,5–3 m înălțime, o compoziție echilibrată înseamnă "
                "trei chenare sus, trei jos și un brâu la mijloc. Pe 2 m, două chenare lungi, dublate "
                "de un chenar interior subțire.",
            ],
            "ghid": ("Reguli de compoziție", [
                ("Spații egale", "8–12 cm între chenare și față de colțuri"),
                ("Necesar de profil", "(lățime × 2) + (înălțime × 2) pentru fiecare chenar"),
                ("Rezervă", "+10% pentru tăieri la 45°"),
            ]),
            "nota": "Compoziția potrivită pentru peretele tău o calculezi în configuratorul de chenare "
                    "de pe decoflairhub.ro.",
            "galerii": [["3004385-12", "3004385-22", "3038496-3"], ["3004385-28", "3002454-4", "3000301-9"]],
        },
        {
            "id": "panouri", "titlu": "Panouri de perete", "scurt": "Textură pe toată suprafața",
            "categorii": ["Panouri de perete", "Plăci decorative", "Lambriuri"],
            "grupare": ("cat", None),
            "deschidere": "3055877-2", "intro_img": "3057479-4",
            "intro": [
                "Panourile de perete aduc relief pe suprafețe mari: caneluri verticale, geometrii "
                "tridimensionale sau lambriu clasic. Lumina laterală le pune în valoare umbrele.",
                "Variantele flexibile urmăresc pereții curbi și coloanele. După chituire și vopsire, "
                "îmbinările dispar, iar peretele se citește ca o singură suprafață.",
            ],
            "ghid": ("Repere de alegere", [
                ("Caneluri fine", "spații mici, lumină razantă"),
                ("Geometrii 3D", "pereți de accent, holuri, recepții"),
                ("Lambriu", "jumătatea de jos a peretelui, cu brâu"),
            ]),
            "galerii": [["3057669-3", "3044537-5", "3055876-6"], ["3050655-2", "3057684-2", "3050634-2"]],
        },
        {
            "id": "plinte", "titlu": "Plinte și profile de finisare", "scurt": "Baza unui interior bine făcut",
            "categorii": ["Plinte", "Plinte de renovare", "Plinte finisate", "Plinte flexibile",
                          "Profile de finisare", "Profile în L", "Profile negre", "Protecții de colț"],
            "grupare": ("cat", {"Profile de finisare": "Profile de finisare", "Profile în L": "Profile de finisare",
                                "Profile negre": "Profile de finisare", "Protecții de colț": "Profile de finisare"}),
            "deschidere": "3027236-4", "intro_img": "3058739-3",
            "intro": [
                "Plinta protejează peretele și leagă pardoseala de arhitectura camerei. O plintă înaltă "
                "dă greutate unui interior clasic; una joasă și dreaptă lasă loc unui design minimalist.",
                "Plintele de renovare acoperă plintele vechi fără demontare. Profilele de finisare "
                "rezolvă colțuri, margini de panouri și treceri între materiale.",
            ],
            "ghid": ("Cum alegi înălțimea", [
                ("Tavan până la 2,60 m", "plinte de 60–100 mm"),
                ("Tavan 2,60–3,00 m", "plinte de 100–150 mm"),
                ("Tavan peste 3,00 m", "plinte de la 150 mm"),
            ]),
            "galerii": [["3027235-3", "3012613-8", "3015801-3"]],
        },
        {
            "id": "rozete", "titlu": "Rozete de tavan", "scurt": "Centrul camerei",
            "categorii": ["Rozete de tavan"],
            "sort": "dim1",
            "deschidere": "3000556-2", "intro_img": "3000551-3",
            "intro": [
                "Rozeta marchează punctul de lumină și dă tavanului o ancoră. Sub o lustră sau o "
                "lampă suspendată, transformă o simplă priză de tavan într-un detaliu de arhitectură.",
                "Diametrul se alege după cameră: cu cât încăperea e mai mare, cu atât rozeta poate fi mai amplă.",
            ],
            "ghid": ("Cum alegi diametrul", [
                ("Cameră până la 12 m²", "rozete până la 400 mm"),
                ("Cameră de 12–25 m²", "rozete de 400–600 mm"),
                ("Cameră peste 25 m²", "rozete de la 600 mm"),
            ]),
            "galerii": [],
        },
        {
            "id": "pilastri", "titlu": "Pilaștri și ancadramente", "scurt": "Verticalitate și cadru",
            "categorii": ["Pilaștri de interior", "Ancadramente de uși"],
            "grupare": ("cat", None),
            "deschidere": "3000725-2", "intro_img": "3038551-2",
            "intro": [
                "Pilaștrii și ancadramentele dau ușilor și golurilor greutate arhitecturală. "
                "Încadrează o trecere, marchează o nișă sau ritmează un perete lung.",
                "Combinați-i cu plinte și cornișe din aceeași linie de design pentru o compoziție unitară.",
            ],
            "galerii": [],
        },
        {
            "id": "montaj", "titlu": "Montaj", "scurt": "Adezivi și unelte",
            "categorii": ["Adezivi", "Unelte și accesorii"],
            "grupare": ("cat", None),
            "deschidere": "3000305-4", "deschidere_pos": "74% 50%", "intro_img": None,
            "intro": [
                "Un montaj curat începe cu adezivul și uneltele potrivite: tăieturi precise la 45°, "
                "lipire pe toată lungimea și îmbinări chituite. Rezultatul se vede după vopsire.",
            ],
            "pasi": [
                ("Aclimatizare", "Lăsați profilele 24 de ore în încăperea în care se montează."),
                ("Măsurare și tăiere", "Tăiați la 45° cu cutia de îmbinare și fierăstrăul cu dinți fini."),
                ("Lipire", "Aplicați adezivul pe spatele profilului, în cordon continuu, și presați pe suport."),
                ("Îmbinări", "Puneți adeziv pe capete, apăsați și îndepărtați imediat surplusul."),
                ("Chituire", "Netezeți îmbinările și golurile cu spatula; lăsați la uscat."),
                ("Vopsire", "Vopsiți cu vopsea acrilică pe bază de apă, în două straturi subțiri."),
            ],
            "galerii": [],
        },
    ],
}

# Denumiri în română pentru unelte (numele de pe ambalaj rămân pentru adezivi).
NUME_RO = {
    "3015199": "Cutie de îmbinare AD",
    "3001009": "Extensii laterale pentru cutia VARIO",
    "3007710": "Echer pliabil",
    "3001013": "Fierăstrău pentru profile, 50 cm",
    "3049481": "Fierăstrău pentru profile, 55 cm",
    "3056661": "Netezitor de îmbinări pentru panouri",
    "3016623": "Clips pentru bandă LED",
    "3001001": "Cutie de îmbinare MB1",
    "3001008": "Cutie de îmbinare VARIO",
    "3003766": "Fierăstrău NOMASTYL®",
    "3000996": "Bandă reflectorizantă",
    "3007709": "Spatulă",
    "3001017": "Trusă VARIO",
    "3001011": "Clips WT4",
}

# ── Exterior ─────────────────────────────────────────────────────────────────

EXTERIOR = {
    "id": "exterior",
    "titlu": "Exterior",
    "subtitlu": "Ancadramente, solbancuri, cornișe, brâuri, pilaștri, coloane și sistemul de montaj",
    "coperta": "bib:11-vila-clasica",
    "spate": "bib:12-casa-contemporana",
    "bun_venit": {
        "img": "bib:18-arcada-curte",
        "titlu": "Fațada spune povestea casei",
        "text": [
            "Ferestrele încadrate, o cornișă sub streașină, un brâu între etaje: câteva linii bine "
            "alese dau unei fațade proporție și o fac să pară construită cu grijă, nu doar tencuită.",
            "Profilele de exterior Deco&Flair Hub sunt făcute pentru climatul nostru: miez de polistiren "
            "expandat de înaltă densitate, acoperit cu un strat de rășini sintetice și nisip cuarțos. "
            "Sunt ușoare, se montează direct pe fațadă și se vopsesc în culoarea casei.",
            "Pentru o fațadă unitară, alegeți profilele din același registru: linii drepte pentru casele "
            "moderne, profile cu muluri pentru cele clasice.",
        ],
        "repere": [
            ("Rezistente", "La impact, îngheț-dezgheț, umiditate și radiații UV."),
            ("Ușoare", "Se lipesc direct pe fațadă, fără ancore și fără structură."),
            ("Vopsibile", "Se vopsesc cu vopsea acrilică de exterior, după amorsare."),
        ],
    },
    "capitole": [
        {
            "id": "ancadramente", "titlu": "Ancadramente pentru ferestre", "scurt": "Fațada începe cu ferestrele",
            "categorii": ["Ancadramente ferestre"], "sort": "dim0",
            "deschidere": "bib:13-terasa-ferestre", "intro_img": "fat:04-casa-galbena-ancadramente-cheie-bolta-cornisa",
            "intro": [
                "Ancadramentul încadrează fereastra și îi dă greutate. Profilele drepte și late se "
                "potrivesc arhitecturii contemporane; cele cu muluri și trepte, caselor clasice.",
                "Lățimea se alege după fereastră și fațadă: pe ferestre mari și fațade ample, "
                "ancadramente de la 130 mm; pe goluri mici, profile mai suple.",
            ],
            "ghid": ("Repere de alegere", [
                ("Fereastră standard", "ancadrament de 100–130 mm"),
                ("Fereastră mare sau fațadă înaltă", "de la 130 mm"),
                ("Combinare", "solbanc dedesubt, cheie de boltă la mijloc"),
            ]),
            "galerii": [["fat:01-casa-terracota-ancadramente-brau", "fat:05-casa-albastra-ancadramente-cornisa",
                         "fat:07-casa-alba-ancadramente-portic"]],
        },
        {
            "id": "solbancuri", "titlu": "Solbancuri, chei de boltă și console", "scurt": "Accentele ferestrei",
            "categorii": ["Solbancuri", "Chei de boltă", "Console / decor"],
            "grupare": ("cat", {"Console / decor": "Chei de boltă și console", "Chei de boltă": "Chei de boltă și console"}),
            "deschidere": "bib:16-solbanc-detaliu", "intro_img": "bib:20-balcon-fatada",
            "intro": [
                "Solbancul așază fereastra pe fațadă și îndepărtează apa de perete. Cheia de boltă "
                "marchează centrul ancadramentului, iar consolele susțin vizual solbancuri și cornișe.",
                "Împreună, transformă un gol de fereastră într-un element de arhitectură.",
            ],
        },
        {
            "id": "cornise-ext", "titlu": "Cornișe și brâuri de fațadă", "scurt": "Liniile orizontale ale casei",
            "categorii": ["Cornișe de fațadă", "Brâuri de fațadă"],
            "grupare": ("cat", None),
            "deschidere": "bib:15-cornisa-acoperis", "intro_img": "fat:08-casa-gri-ancadramente-cornisa",
            "intro": [
                "Cornișa termină fațada sub streașină; brâul marchează nivelurile și leagă ferestrele "
                "între ele. Sunt liniile care ordonează o fațadă.",
                "Pe case cu un singur nivel, o cornișă amplă dă prestanță. Pe clădiri cu etaj, brâul "
                "dintre niveluri împarte înălțimea și reduce senzația de masivitate.",
            ],
            "galerii": [["fat:02-casa-crem-ancadramente-gri-portic", "fat:09-casa-verde-salvie-ancadramente-brau",
                         "fat:10-casa-piersica-ancadramente-cornisa-pilastri"]],
        },
        {
            "id": "pilastri-ext", "titlu": "Pilaștri, coloane și colțare", "scurt": "Structură și volum",
            "categorii": ["Pilaștri", "Coloane", "Colțare / bosaje"],
            "grupare": ("cat", None),
            "deschidere": "bib:14-intrare-pilastri", "intro_img": "bib:17-colt-fatada",
            "intro": [
                "Pilaștrii și coloanele încadrează intrarea și dau ritm fațadelor lungi. Colțarele, "
                "cu aspect de bosaje, întăresc vizual muchiile clădirii.",
                "Sunt elementele care dau unei case caracter clasic, fără greutatea pietrei.",
            ],
        },
        {
            "id": "ornamente-ext", "titlu": "Termosistem, ornamente și garduri", "scurt": "Suprafață și finisaj",
            "categorii": ["Termosistem decorativ", "Ornamente 3D", "Capace gard"],
            "grupare": ("cat", {"Ornamente 3D": "Ornamente și capace de gard", "Capace gard": "Ornamente și capace de gard"}),
            "deschidere": "bib:19-gard-capace", "intro_img": "fat:06-casa-taupe-coltare-bosaje-ancadramente-cornisa",
            "intro": [
                "Panourile de termosistem decorativ aduc rosturi și textură pe suprafețe mari, peste "
                "izolația fațadei. Ornamentele 3D marchează frontoane și intrări.",
                "Capacele de gard termină stâlpii și zidurile de împrejmuire în aceeași linie cu fațada.",
            ],
        },
        {
            "id": "montaj-ext", "titlu": "Montaj la exterior", "scurt": "Sistemul ADRo",
            "categorii": ["Accesorii montaj (ADRo)"],
            "deschidere": "repo:decoflairhub-catalog-2027/assets/calitate.jpg", "intro_img": None,
            "intro": [
                "Profilele de fațadă se montează cu un sistem complet: amorsă, adeziv de lipire, adeziv "
                "de îmbinare și rășină de chituire. Toate sunt gândite să lucreze împreună, pe fațade "
                "expuse la soare, îngheț și ploaie.",
            ],
            "pasi": [
                ("Suportul", "Fațada trebuie să fie curată, uscată și plană. Suprafețele absorbante se amorsează cu ADRO-PRIME."),
                ("Tăiere", "Profilele se taie la 45° cu un fierăstrău lung, cu dinți fini."),
                ("Lipire", "ADRO-FIX se aplică pe toată suprafața de contact; profilul se presează pe fațadă."),
                ("Îmbinări", "Capetele se lipesc cu ADRo-Kit A+B, care împiedică infiltrarea apei."),
                ("Chituire", "Îmbinările și muchiile se finisează cu rășina ADRO-QUARTZ."),
                ("Vopsire", "După uscare, profilele se vopsesc cu vopsea acrilică de exterior."),
            ],
        },
    ],
}

# Imaginile produselor ADRo (în selecția de exterior a repo-ului).
ADRO_IMG = {
    "ADRo-Kit A+B-3KG": "decoflairhub-selectie-exterior/imagini/Adro-Kit-A-B-Ext-3kg/Adro-Kit-A-B-Ext-3kg-01-produs.jpg",
    "Adro-Fix4": "decoflairhub-selectie-exterior/imagini/Adeziv-profiluri-decorative-exterior-ADR/Adeziv-profiluri-decorative-exterior-ADR-01-produs.jpg",
    "Adro-Prime1": "decoflairhub-selectie-exterior/imagini/Amorsa-fatada-sau-interior-ADRO-PRIME-1L/Amorsa-fatada-sau-interior-ADRO-PRIME-1L-01-produs.jpg",
    "Adro-Quartz1.5": "decoflairhub-selectie-exterior/imagini/Rasina-chituire-profiluri-decorative-ext/Rasina-chituire-profiluri-decorative-ext-01-produs.jpg",
}

ADRO_ROL = {
    "Adro-Prime1": "Amorsă pentru suport",
    "Adro-Fix4": "Adeziv de lipire",
    "ADRo-Kit A+B-3KG": "Adeziv de îmbinare",
    "Adro-Quartz1.5": "Rășină de chituire",
    "FIERASTRAU 60CM": "Unealtă de tăiere",
}
