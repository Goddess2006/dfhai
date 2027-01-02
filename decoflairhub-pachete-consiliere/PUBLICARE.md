# Pachete de consiliere Deco&Flair Hub

Ruta propusă este `/servicii/pachete-consiliere/`. Pagina are două intrări vizuale către tarifele de interior și exterior, un comutator și carduri comparative. Legăturile cu fragmentele `#interior` și `#exterior` deschid direct categoria potrivită. Are șase ambianțe WebP și nu cere instalare de pachete JavaScript.

## Instalare pentru developer

1. În arhiva de livrare, directorul `public/servicii/pachete-consiliere/` conține fișierele care se publică. Copiază directorul în webroot sau configurează ruta să servească acel `index.html`. Păstrează slash-ul final și structura relativă pentru CSS, JS, imagini și JSON.
2. Servește ruta exactă înaintea regulilor de fallback ale magazinului, cu HTTP 200 și HTTPS. Adaugă linkul „Pachete de consiliere” în meniul Servicii și lângă invitația de pe pagina Randări 3D. Actualizează sitemapul dacă ruta propusă este cea finală. Dacă se schimbă ruta, actualizează și metadatele canonical și Open Graph din `index.html`.
3. Pentru șabloanele native, folosește pagina autonomă drept referință. Separă stilurile globale ale paginii de stilurile magazinului și păstrează elementele și atributele pe care le folosește `pagina.js`. Resursele publicate în acest pachet sunt pentru varianta autonomă.
4. După publicare verifică imaginile și CSS, cele două intrări vizuale și comutatorul pe mobil, cele două formulare de deplasare și configurația de plată. `PREVIZUALIZARE-LOCALA.html` se deschide separat în browser, cu stiluri și imagini incluse, pentru verificarea vizuală.

## Tarife propuse în lei per pachet

| Serviciu | Interior | Exterior |
|---|---:|---:|
| Consiliere online | 340 | 400 |
| Măsurători la adresă | 630 | 800 |
| Randare cu profile din portofoliul Hub | 1.020 | 1.370 |

Tarifele sunt propuneri pentru pachetele descrise, cu limite în camere, suprafață ori număr de fațade. Înainte de activare, confirmă intern totalul plătibil și tratamentul TVA, livrabilele, termenele, politica aplicabilă serviciilor și punctul exact de plecare al echipei. Regula din pagină folosește București și Ilfov și maximum 40 km rutieri de la punctul de plecare al echipei, cu verificare înainte de plată. Pentru adrese în afara zonei standard se poate solicita o verificare.

## Activarea plății cu cardul

Checkoutul public Hub verificat rulează în mod de simulare și oferă transfer bancar și ramburs. Pachetul se conectează la pagini de plată găzduite de procesator. Fișierul `checkout-config.json` este gol ca să nu existe plăți active în previzualizare.

1. Creează în contul de comerciant câte un link de plată găzduit pentru pachetele online, cu suma și moneda RON stabilite în procesator. Setează colectarea datelor de facturare și a adresei de e-mail necesare programării. Folosește linkuri de test pentru prima verificare.
2. Adaugă originea comercială exactă a fiecărei gazde în `checkoutOrigins`. Adaugă fiecare link public în `packages`, sub codul de mai jos, cu `priceLei` numeric, folosind punct pentru zecimale, și `url` complet HTTPS. JavaScript-ul activează butonul numai când originea figurează în listă și suma configurată coincide cu tariful afișat. Suma achitată este cea stabilită în procesator. Confirmă că pachetul și suma de la procesator sunt corecte înainte de lansare.

| Cod | Preț în lei, format JSON |
|---|---:|
| `interior-consiliere` | `340` |
| `interior-randare` | `1020` |
| `exterior-consiliere` | `400` |
| `exterior-randare` | `1370` |

Exemplu de structură pentru un link. Domeniul și URL-ul din exemplu sunt substituenți.

```json
{
  "checkoutOrigins": ["https://procesator.example"],
  "packages": {
    "interior-consiliere": {
      "priceLei": 340,
      "url": "https://procesator.example/link-public-pachet"
    }
  }
}
```

3. Butonul activ deschide direct pagina găzduită. Confirmă plățile și comenzile din contul procesatorului sau prin integrarea autorizată a echipei. Datele cardului sunt colectate de procesator. Configurația paginii conține numai URL-uri publice.
4. Pentru măsurători, cererea se compune în aplicația de e-mail. Echipa confirmă adresa, distanța, tariful și disponibilitatea, apoi trimite clientului linkul oficial de plată pentru vizita confirmată. Pagina păstrează această etapă chiar dacă există o configurare de plată pentru același cod.
5. Înainte de activarea producției, verifică cele patru linkuri în mediul de test al comerciantului, pagina de confirmare a procesatorului și fluxul echipei pentru programare, randări și vizite. La integrarea în șablonul Hub, autorizează CSS, JavaScript și configurarea în CSP-ul existent.

## Repere de piață

- Consultanța de interior are repere publice între 250 și 300 lei pentru aproximativ o oră. Vizita are repere de 500 lei în București și 600 lei pentru maximum două ore în Iași. Livrabilele diferă între furnizori. [Artsy Interior Design](https://artsy-interior-design.webnode.ro/lista-de-preturi/) și [Ariess Design](https://www.ariessdesign.ro/servicii-si-tarife/)
- Pentru măsurători legate de profile de exterior există un reper de 500 lei plus TVA pentru maximum două ore, cu condiții separate pentru deplasare. [ProfileDecorative.net](https://profiledecorative.net/content/6-servicii-conexe)
- Un furnizor de randări publică 650 lei pentru un studio și 750–1.200 lei pentru exterior, în funcție de casă. Un specialist în profile publică un tarif de 300 EUR pentru simularea fără achiziție. Oferta Hub separă randarea de vizită și include identificarea profilelor din portofoliu. Tarifele sunt repere, cu livrabile diferite. [Patrudoizero Design](https://patrudoizero.ro/servicii-de-randare-3d-profesionale-patrudoizero/) și [Profil Decor](https://profildecor.ro/randare-3d/)
