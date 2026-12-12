# Deco&Flair Hub · Catalog 2027

- `livrare/DecoFlairHub-Catalog-2027-interactiv.html` se deschide în browser. Imaginile, cuprinsul, căutarea, filtrele și lista de repere salvate funcționează local. Salvarea persistă când browserul permite stocare locală. Pentru descărcarea PDF-ului din catalog, păstrează PDF-ul lângă fișierul HTML.
- `livrare/DecoFlairHub-Catalog-2027-A4.pdf` are 20 de pagini A4 portret în ordinea de lectură, cu margini albe, fără bleed și fără semne de tăiere. PDF RGB, cu text selectabil. Tipografia face impoziția în funcție de formatul de coală.
- `livrare/Previzualizare.jpg` prezintă șase pagini din broșură.

Selecția editorială are 49 de repere din 12 capitole. Nu presupune un clasament de vânzări. Identitatea vizuală folosește simbolul și logotipul Deco&Flair Hub din demo, paleta de fildeș, roz mineral și cerneală. Domeniul decoflairhub.ro apare pe fiecare pagină. La verificarea din 12.12.2026 adresa a afișat o pagină de eroare HTTPS. Fișele produselor trimit la adresele din exportul public Deco&Flair, iar legăturile de servicii și configuratoare folosesc versiunea demo.

## Surse

- Reperele și atributele afișate sunt selectate după ID din `decoflair-export-migrare/produse/produse-complet.csv`. Pentru reperele de interior cu corespondent după cod sau EAN, fotografia vine din fișa oficială NOËL & MARQUET. Pentru celelalte repere se folosește imaginea disponibilă din exportul Deco&Flair.
- Paginile de plinte, tavan, chenare, iluminat și panouri folosesc selecția de ambianțe contemporane ilustrative din demo, definită în `decoflairhub-demo/ambients.py`. Pagina Experiență folosește cadrul 27 din [portofoliul public Deco&Flair](https://decoflair.ro/portofoliu). Paginile de servicii preiau cele patru decupaje din panorama Deco&Flair Hub. Celelalte imagini ilustrative sunt din biblioteca comună sau din proiecte Deco&Flair anterioare.
- Desenele de secțiune FD2 și NA147 provin din folderele de selecție interior și exterior. Textul despre servicii și experiență se bazează pe [prezentarea publică a echipei](https://decoflair.ro/despre-noi).
- Coperta din `assets/coperta.jpg` a fost generată pentru acest catalog cu ImageGen integrat.

## Regenerare

Din rădăcina repository-ului, rulează `python3 decoflairhub-catalog-2027/build.py`. Pentru PDF, deschide noul HTML în Chromium și exportă în modul print cu setarea de fundal activă și dimensiunea CSS A4, scară 100%, fără antetul și subsolul browserului. Generează toate imaginile înainte de exportul automat.

### Promptul copertei

Vertical 3:4 high-end photographic cover for a contemporary Romanian architecture and interior design catalog. Single refined real-world modern villa, photographed from inside the living room through a large open corner glazing onto the same villa's clean limestone-white facade courtyard. In foreground to right, a quiet warm ivory plaster wall with precisely built simple rectangular white decorative wall mouldings catches late-morning soft natural light, pale ash flooring, tiny glimpse of oatmeal upholstery. Outdoors to left, disciplined contemporary architecture, crisp minimalist window surrounds and a shallow projecting cornice, off-white mineral render, one dark muted olive tree. A little oxidized blue steel outside, stone and chalk colors, understated natural material contrasts, no strong pink cast. Natural limestone and plaster textures, exact realistic geometry, cozy but clean. One coherent view, no split-screen, no people, no typography, logos or borders. Professional architectural editorial photograph, authentic Romanian temperate light, avoid CGI gloss, avoid fussy decoration, wide eye-level perspective. Subject details should survive a landscape crop around the middle.
