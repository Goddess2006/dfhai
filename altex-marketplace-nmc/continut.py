# -*- coding: utf-8 -*-
"""Conținut editorial unic pentru listarea pe Altex Marketplace (24 de produse NMC).
Specificațiile tehnice (dimensiuni, EAN, preț, stoc, imagini) vin din tools/sursa-nmcromania.json,
extrase de pe nmcromania.ro la 08.12.2026. Aici se scriu doar textele."""

# Rubrica Altex propusă: cale + subrubrica. Taxonomia exactă se alege în contul de vânzător.
RUBRICI = {
    'cornise':  'Casă & Bricolaj > Finisaje interioare > Profile decorative > Cornișe decorative tavan',
    'led':      'Casă & Bricolaj > Finisaje interioare > Profile decorative > Profile pentru bandă LED',
    'plinte':   'Casă & Bricolaj > Finisaje interioare > Profile decorative > Plinte decorative',
    'brauri':   'Casă & Bricolaj > Finisaje interioare > Profile decorative > Brâuri și baghete de perete',
    'flex':     'Casă & Bricolaj > Finisaje interioare > Profile decorative > Profile flexibile',
    'coltare':  'Casă & Bricolaj > Finisaje interioare > Profile decorative > Colțare și ornamente decorative',
}
# Rubrica de rezervă, dacă subrubricile de mai sus nu există în arborele Altex.
RUBRICA_REZERVA = 'Casă & Bricolaj > Materiale de construcții > Finisaje > Profile decorative interior'

P = []
def add(**k): P.append(k)

# ---------------------------------------------------------------- LED
add(cod='IL10', rub='led', tip='Plintă decorativă cu canal pentru bandă LED',
titlu='Plintă decorativă LED NMC Wallstyl IL10, polimer dur, 80 x 23 mm, 2 m, albă, vopsibilă',
scurt='Plintă albă din polimer dur cu canal pentru bandă LED: lumină caldă la nivelul pardoselii, cabluri ascunse și protecție pentru perete. Bară de 2 m, gata de vopsit.',
kw=['plinta led','plinta cu banda led','plinta iluminata','plinta polimer dur','plinta mascare cabluri','plinta alba parchet','NMC IL10','Wallstyl IL10'],
body='''<h2>Plinta care aprinde lumina acolo unde nu te aștepți: IL10</h2>
<p>Majoritatea plintelor doar închid rostul dintre perete și pardoseală. <strong>Plinta Wallstyl IL10 de la NMC</strong> face în plus ceva ce se vede imediat: integrează o bandă LED și desenează o linie de lumină chiar deasupra pardoselii. Holul devine sigur noaptea fără să aprinzi lustra, dormitorul capătă o lumină de veghe discretă, iar livingul primește acel efect de „perete care plutește” întâlnit în hoteluri și showroomuri.</p>
<h3>De ce IL10</h3>
<ul>
<li><strong>Lumină integrată, nu adăugată:</strong> banda LED intră în profil și nu mai stă lipită la vedere pe perete sau sub mobilier.</li>
<li><strong>Cablurile dispar:</strong> spatele profilului lasă loc pentru cabluri subțiri, deci nu mai ai nevoie de canal separat.</li>
<li><strong>Polimer dur HDPS:</strong> profilul rezistă la lovituri de aspirator, la mop și la umezeala de la curățenie mult mai bine decât MDF-ul sau lemnul.</li>
<li><strong>Linie contemporană:</strong> 80 mm înălțime, fața dreaptă, potrivită cu parchet, gresie mare, microciment sau rășină.</li>
<li><strong>Preamorsată din fabrică:</strong> o lași albă sau o vopsești în culoarea peretelui ori a ușilor.</li>
</ul>
<h3>Unde arată cel mai bine</h3>
<p>Pe holuri lungi, pe scări interioare, în dormitoare (ca lumină de noapte), în livinguri minimaliste, în spații comerciale, birouri și HoReCa, unde contează atmosfera și ghidajul vizual.</p>
<h3>Montaj</h3>
<p>Se lipește pe perete cu adezivul <strong>Adefix</strong>, iar îmbinările dintre bare se fac cu <strong>Adefix Plus</strong>. Nu ai nevoie de șuruburi, dibluri sau găuri. Montează banda LED înainte de finisarea îmbinărilor și lasă acces la sursa de alimentare. Vopsește doar cu vopsea pe bază de apă, fără solvenți.</p>
<p><em>Banda LED, sursa de alimentare și adezivii nu sunt incluși.</em></p>''')

add(cod='IL12', rub='led', tip='Profil decorativ pentru bandă LED',
titlu='Profil decorativ LED NMC Wallstyl IL12, polimer dur, 20 x 25 mm, 2 m, alb, pentru bandă LED',
scurt='Profil compact din polimer dur pentru bandă LED. Creează linii de lumină pe tavan, pe pereți, în nișe sau în jurul mobilierului. Bară de 2 m, albă, vopsibilă.',
kw=['profil banda led','profil led tavan','cornisa banda led','profil decorativ led','profil polimer dur','NMC IL12','Wallstyl IL12'],
body='''<h2>IL12: o linie de lumină cu secțiune de numai 20 x 25 mm</h2>
<p>Iluminatul liniar a devenit semnătura interioarelor moderne, dar profilele din aluminiu arată tehnic și rece. <strong>Profilul Wallstyl IL12</strong> ascunde banda LED într-o formă decorativă albă, mată, din polimer dur, care se integrează în perete ca o parte din arhitectură, nu ca un accesoriu montat ulterior.</p>
<h3>Ce poți construi cu IL12</h3>
<ul>
<li><strong>Tavan „plutitor”:</strong> lumină de-a lungul liniei dintre perete și tavan, fără cornișă masivă.</li>
<li><strong>Accente pe pereți:</strong> linii orizontale sau verticale în spatele patului, al televizorului sau al canapelei.</li>
<li><strong>Nișe și rafturi:</strong> lumină difuză în biblioteci, dressinguri, bucătării sau zone de bar.</li>
<li><strong>Spații comerciale:</strong> ghidaj luminos pentru vitrine, recepții și holuri.</li>
</ul>
<h3>De ce polimer dur</h3>
<p>Materialul de înaltă densitate (HDPS) are muchii precise și suprafață netedă. Rezistă la șocuri, nu se umflă la umezeală și nu crapă în timp. Profilul vine preamorsat. Îl poți lăsa alb sau îl poți vopsi cu vopsea acrilică pe bază de apă, în aceeași nuanță cu peretele, ca să rămână vizibilă doar lumina.</p>
<h3>Montaj curat</h3>
<p>Se lipește cu <strong>Adefix</strong>, iar îmbinările se fac cu <strong>Adefix Plus</strong>, fără praf și fără găurit. Bara de 2 m se taie ușor cu fierăstrăul și cutia de tăiere la unghi. Prevezi traseul cablului și poziția sursei înainte de montaj.</p>
<p><em>Banda LED, sursa și adezivii nu sunt incluși. Pentru varianta neagră există modelul IL12 Black.</em></p>''')

add(cod='IL3', rub='led', tip='Cornișă tavan pentru iluminat indirect',
titlu='Cornișă tavan LED NMC Wallstyl IL3, iluminat indirect, polimer dur, 50 x 33 mm, 2 m, albă',
scurt='Cornișă compactă pentru iluminat indirect: banda LED se ascunde în profil și luminează tavanul uniform, fără puncte vizibile. Polimer dur, 50 x 33 mm, bară de 2 m.',
kw=['cornisa led','cornisa iluminat indirect','cornisa tavan banda led','scafa led','cornisa polimer dur','NMC IL3','Wallstyl IL3'],
body='''<h2>IL3: lumină indirectă pe tavan, fără scafă din gips-carton</h2>
<p>Efectul de tavan luminat din spate cerea, până de curând, scafe din gips-carton, praf, zile de lucru și un buget pe măsură. <strong>Cornișa Wallstyl IL3</strong> obține aceeași lumină caldă și uniformă cu un profil de doar 50 x 33 mm, lipit pe perete în câteva ore. Banda LED stă ascunsă în cornișă, iar lumina se răsfrânge pe tavan fără puncte vizibile.</p>
<h3>Avantaje reale</h3>
<ul>
<li><strong>Discretă:</strong> secțiunea mică se potrivește camerelor cu înălțime standard, unde o cornișă mare ar apăsa vizual.</li>
<li><strong>Fără lucrări grele:</strong> nu modifici tavanul, nu tragi profile metalice și nu tencuiești.</li>
<li><strong>Polimer dur grafitat:</strong> stabil, rezistent la șocuri și la umezeală, deci potrivit și pentru bucătărie sau baie.</li>
<li><strong>Linie atemporală:</strong> forma simplă, albă și mată merge în interioare moderne, scandinave sau clasice simplificate.</li>
</ul>
<h3>Unde o recomandăm</h3>
<p>Dormitoare, livinguri, camere de copii (ca lumină de seară), holuri, birouri și spații HoReCa în care atmosfera contează mai mult decât intensitatea luminii.</p>
<h3>Montaj și finisare</h3>
<p>Se fixează pe perete, sub tavan, cu adezivul <strong>Adefix</strong>, lăsând spațiul necesar pentru bandă. Colțurile se taie la 45° și se îmbină cu <strong>Adefix Plus</strong>. Profilul vine preamorsat. Pentru vopsire folosește vopsea fără solvenți.</p>
<p><em>Pentru o lumină mai amplă și o cornișă mai prezentă, vezi IL4 (60 x 36 mm). Banda LED și adezivii nu sunt incluși.</em></p>''')

add(cod='IL4', rub='led', tip='Cornișă tavan pentru iluminat indirect',
titlu='Cornișă tavan LED NMC Wallstyl IL4, iluminat indirect, polimer dur, 60 x 36 mm, 2 m, albă',
scurt='Cornișă cu fața dreaptă, înclinată, pentru bandă LED și iluminat indirect al tavanului. Polimer dur rezistent, 60 x 36 mm, bară de 2 m, gata de vopsit.',
kw=['cornisa led tavan','cornisa iluminat indirect','profil led tavan','cornisa moderna','cornisa polimer dur','NMC IL4','Wallstyl IL4'],
body='''<h2>IL4: linie geometrică și tavan luminat din spate</h2>
<p><strong>Cornișa Wallstyl IL4</strong> e alegerea pentru cei care vor iluminat indirect cu linie modernă. Fața dreaptă și înclinată a profilului desenează o muchie geometrică netă la îmbinarea dintre perete și tavan, iar în spatele ei banda LED proiectează lumina în sus, pe tot tavanul. Ziua cornișa se vede ca un detaliu arhitectural curat. Seara devine sursă de lumină ambientală.</p>
<h3>De ce IL4</h3>
<ul>
<li><strong>Design arhitectural:</strong> fără curbe clasice, se potrivește cu interioare minimaliste, industriale sau contemporane.</li>
<li><strong>Spațiu generos pentru LED:</strong> secțiunea de 60 x 36 mm ascunde complet banda, chiar privită de aproape.</li>
<li><strong>Rezistentă:</strong> polimerul dur nu absoarbe umezeala și nu se deformează, deci poate fi montată în bucătării, băi și spații comerciale.</li>
<li><strong>Gata de vopsit:</strong> suprafața preamorsată preia uniform orice nuanță de vopsea pe bază de apă.</li>
</ul>
<h3>Idei de amenajare</h3>
<p>Pe tot perimetrul livingului, pentru lumină de seară fără spoturi. Doar pe peretele cu patul, ca accent. În birouri și săli de ședințe, unde lumina indirectă obosește mai puțin ochii. În restaurante și saloane, pentru o atmosferă caldă.</p>
<h3>Montaj</h3>
<p>Se lipește pe perete cu <strong>Adefix</strong>, iar îmbinările și colțurile se fac cu <strong>Adefix Plus</strong>. Se taie cu fierăstrău fin și cutie de tăiere la unghi. Montajul nu face praf și nu cere șuruburi.</p>
<p><em>Varianta mai compactă este IL3 (50 x 33 mm). Banda LED, sursa și adezivii nu sunt incluși.</em></p>''')

# ---------------------------------------------------------------- CORNIȘE
add(cod='Z17', rub='cornise', tip='Cornișă decorativă tavan',
titlu='Cornișă decorativă tavan NMC Arstyl Z17, poliuretan, 79 x 114 mm, 2 m, albă, vopsibilă',
scurt='Cornișă clasică amplă din poliuretan, cu proiecție de 114 mm pe tavan, pentru încăperi înalte și amenajări elegante. Detalii fine, albă, preamorsată, bară de 2 m.',
kw=['cornisa poliuretan','cornisa tavan clasica','cornisa decorativa mare','scafa tavan','bagheta tavan poliuretan','NMC Z17','Arstyl Z17'],
body='''<h2>Z17: cornișa care dă proporție camerelor înalte</h2>
<p>În încăperile cu tavan înalt, o cornișă subțire se pierde. <strong>Cornișa Arstyl Z17</strong> are 79 mm pe perete și 114 mm pe tavan, iar această proiecție generoasă e cea care dă camerei aspectul unui apartament interbelic sau al unei reședințe clasice. Profilul cu trepte succesive și curba amplă fac tranziția de la perete la tavan fluidă și plină de umbre fine.</p>
<h3>De ce poliuretan Arstyl</h3>
<ul>
<li><strong>Detaliu precis:</strong> poliuretanul turnat păstrează muchiile și curbele fin, ca la ipsosul tradițional.</li>
<li><strong>Ușor și stabil:</strong> nu are greutatea ipsosului, nu crapă și nu se deformează la variații de temperatură.</li>
<li><strong>Rezistent la umezeală:</strong> poate fi montat și în băi sau bucătării bine ventilate.</li>
<li><strong>Ascunde imperfecțiunile:</strong> acoperă fisurile și neregularitățile de la colțul dintre perete și tavan.</li>
</ul>
<h3>Stiluri potrivite</h3>
<p>Clasic, neoclasic, romantic, baroc venețian sau „modern classic”. Arată spectaculos lângă chenare de perete Z10 cu colțare Z101 sau Z103 și lângă rozete de tavan.</p>
<h3>Montaj și finisare</h3>
<p>Se lipește pe perete și pe tavan cu <strong>Adefix</strong>. Îmbinările dintre bare și colțurile la 45° se fac cu <strong>Adefix Plus</strong>, iar rosturile se chituiesc cu Adefix. Suprafața preamorsată se vopsește cu vopsea pe bază de apă, în alb sau în culoarea tavanului ori a pereților.</p>
<p><em>Pentru înălțimi standard (2,50–2,80 m) recomandăm Z19 (79 x 79 mm), din aceeași familie.</em></p>''')

add(cod='Z19', rub='cornise', tip='Cornișă decorativă tavan',
titlu='Cornișă decorativă tavan NMC Arstyl Z19, poliuretan, 79 x 79 mm, 2 m, albă, vopsibilă',
scurt='Cornișă din poliuretan cu profil clasic echilibrat, 79 x 79 mm, pentru încăperi cu înălțime standard. Ascunde fisurile dintre perete și tavan. Albă, preamorsată, 2 m.',
kw=['cornisa tavan poliuretan','cornisa decorativa','cornisa clasica','plinta tavan','bagheta tavan','NMC Z19','Arstyl Z19'],
body='''<h2>Z19: profil clasic, proporții corecte pentru orice cameră</h2>
<p><strong>Cornișa Arstyl Z19</strong> are proporții egale, 79 mm pe perete și 79 mm pe tavan. Așa se integrează firesc în locuințele cu înălțime obișnuită, fără să încarce spațiul. Treptele fine de pe margini și curba centrală creează un joc discret de lumină și umbră, care face colțul tavanului să pară lucrat de un meșter stucator.</p>
<h3>Ce câștigi</h3>
<ul>
<li><strong>Un finisaj profesionist:</strong> colțul dintre perete și tavan, de obicei cel mai neregulat, devine o linie perfectă.</li>
<li><strong>Poliuretan de calitate:</strong> detaliu precis, greutate mică, stabilitate dimensională și rezistență la umezeală.</li>
<li><strong>Versatilitate stilistică:</strong> se potrivește atât în clasic, cât și în contemporan cu tușe tradiționale.</li>
<li><strong>Gata de vopsit:</strong> preamorsată din fabrică. O poți vopsi în contrast pentru un efect îndrăzneț.</li>
</ul>
<h3>Unde se folosește</h3>
<p>Living, sufragerie, dormitor, hol, birou, camere de hotel și pensiuni. Pentru o compoziție completă, combin-o cu un brâu de perete (Z10 sau Z13) și cu plinte din gama Wallstyl.</p>
<h3>Montaj</h3>
<p>Aplică adezivul <strong>Adefix</strong> pe cele două fețe de contact și presează cornișa pe poziție. Colțurile se taie la 45°, iar îmbinările se lipesc cu <strong>Adefix Plus</strong>. Rosturile rămase se finisează cu Adefix, apoi se vopsește cu vopsea pe bază de apă.</p>
<p><em>Pentru camere înalte sau un efect mai impunător, vezi Z17 (79 x 114 mm). Există și varianta flexibilă, Z19 Flex, pentru pereți curbi.</em></p>''')

add(cod='WT17', rub='cornise', tip='Cornișă decorativă tavan',
titlu='Cornișă decorativă tavan NMC Wallstyl WT17, polimer dur, 95 x 95 mm, 2 m, albă, vopsibilă',
scurt='Cornișă din polimer dur cu profil în trepte, 95 x 95 mm, elegantă în interioare moderne și clasice. Rezistentă la șocuri și umezeală, preamorsată, bară de 2 m.',
kw=['cornisa polimer dur','cornisa tavan moderna','cornisa decorativa alba','cornisa in trepte','scafa decorativa','NMC WT17','Wallstyl WT17'],
body='''<h2>WT17: cornișă în trepte, între modern și clasic</h2>
<p><strong>Cornișa Wallstyl WT17</strong> are un profil construit din trepte succesive, care urcă de pe perete spre tavan. Rezultatul e un detaliu arhitectural cu prezență, la 95 x 95 mm, dar fără ornamente încărcate. E genul de cornișă care se potrivește la fel de bine într-un apartament contemporan și într-o casă cu mobilier clasic.</p>
<h3>De ce WT17</h3>
<ul>
<li><strong>Secțiune generoasă:</strong> 95 mm pe fiecare latură, potrivită pentru livinguri mari, camere înalte și spații de recepție.</li>
<li><strong>Polimer dur Wallstyl:</strong> mai rezistent la lovituri decât polistirenul expandat, cu muchii nete care nu se ciobesc la montaj.</li>
<li><strong>Rezistent la umezeală și UV:</strong> nu se îngălbenește și nu se umflă.</li>
<li><strong>Versatil:</strong> treptele creează umbre fine care pun în valoare atât culorile închise, cât și albul pur.</li>
</ul>
<h3>Recomandări de stil</h3>
<p>Vopsește cornișa în aceeași culoare cu tavanul ca să „ridici” vizual camera, sau în culoarea pereților (color drenching) pentru un efect de design actual. În spațiile HoReCa și în birourile reprezentative conferă imediat un aer premium.</p>
<h3>Montaj</h3>
<p>Se lipește cu <strong>Adefix</strong> pe perete și pe tavan, iar îmbinările se fac cu <strong>Adefix Plus</strong>. Se taie ușor cu fierăstrău cu dinți fini. Finisarea se face cu vopsea pe bază de apă.</p>''')

add(cod='WT10', rub='cornise', tip='Cornișă decorativă tavan',
titlu='Cornișă decorativă tavan NMC Wallstyl WT10, polimer dur, 84 x 84 mm, 2 m, albă, vopsibilă',
scurt='Cornișă armonioasă din polimer dur, 84 x 84 mm, cu profil curb clasic și margini în trepte. Rezistentă la șocuri și umezeală, ascunde imperfecțiunile. Bară de 2 m.',
kw=['cornisa polimer dur','cornisa tavan','cornisa clasica alba','bagheta tavan','plinta tavan','NMC WT10','Wallstyl WT10'],
body='''<h2>WT10: curba clasică, în varianta rezistentă</h2>
<p><strong>Cornișa Wallstyl WT10</strong> reia profilul curb clasic, cu trepte fine pe margini, într-un material de generație nouă: polimerul dur de înaltă densitate. Ai linia elegantă a unei cornișe de ipsos, dar cu o rezistență pe care ipsosul și polistirenul expandat nu o au. La 84 x 84 mm, se potrivește în majoritatea locuințelor și le dă un aer îngrijit, finisat.</p>
<h3>Puncte forte</h3>
<ul>
<li><strong>Muchii nete și suprafață netedă:</strong> fără granulația specifică polistirenului expandat.</li>
<li><strong>Rezistență mare la șocuri:</strong> nu se strivește la manevrare, nici la montaj.</li>
<li><strong>Stabilă la umezeală:</strong> potrivită pentru bucătării și băi.</li>
<li><strong>Maschează defectele:</strong> ascunde fisurile și liniile inegale dintre perete și tavan.</li>
</ul>
<h3>Pentru ce proiecte</h3>
<p>Renovări de apartamente, case noi, camere de hotel, cabinete și birouri. Combinația WT10 cu plinta FL1 și brâul WL3 dă un interior coerent, în aceeași familie Wallstyl.</p>
<h3>Montaj și vopsire</h3>
<p>Lipire cu <strong>Adefix</strong>, îmbinări cu <strong>Adefix Plus</strong>, chituire cu Adefix. Profilul vine preamorsat din fabrică. Pentru vopsire se recomandă vopsea acrilică pe bază de apă.</p>''')

add(cod='SL', rub='cornise', tip='Cornișă decorativă tavan',
titlu='Cornișă decorativă tavan NMC Nomastyl SL, polistiren extrudat, 100 x 100 mm, 2 m, albă',
scurt='Cornișă clasică mare din polistiren extrudat, 100 x 100 mm, ușoară și accesibilă, pentru amenajări clasice și romantice. Ascunde imperfecțiunile, se vopsește. Bară de 2 m.',
kw=['cornisa polistiren','cornisa tavan polistiren','cornisa decorativa ieftina','cornisa clasica','scafa polistiren','NMC SL','Nomastyl SL'],
body='''<h2>SL: efect clasic amplu, la un buget prietenos</h2>
<p><strong>Cornișa Nomastyl SL</strong> e soluția inteligentă când vrei o cornișă mare, de 100 x 100 mm, cu aer clasic, fără costul poliuretanului. Profilul simetric, cu curbă centrală și margini în trepte, aduce tavanului adâncime și eleganță în stil clasic, romantic sau baroc venețian.</p>
<h3>De ce Nomastyl</h3>
<ul>
<li><strong>Polistiren extrudat, nu expandat:</strong> suprafață mai fină și mai densă, fără bobițe vizibile.</li>
<li><strong>Foarte ușoară:</strong> se montează simplu, chiar și pe tavane mai puțin perfecte, de o singură persoană.</li>
<li><strong>Raport preț/efect excelent:</strong> ideală pentru camere mari, unde ai nevoie de mulți metri liniari.</li>
<li><strong>Ascunde neregularitățile:</strong> acoperă fisuri, linii strâmbe și trecerile de la tapet sau vopsea.</li>
</ul>
<h3>Unde se potrivește</h3>
<p>Sufragerii, dormitoare, holuri și case de vacanță, dar și proiecte rezidențiale ori pensiuni unde bugetul pe metru liniar contează.</p>
<h3>Montaj</h3>
<p>Se lipește cu <strong>Adefix</strong>, iar îmbinările se fac cu <strong>Adefix Plus</strong>. Pentru tăieturi curate folosește o lamă bine ascuțită sau un fierăstrău fin. Vopsește doar cu vopsea pe bază de apă: solvenții dizolvă polistirenul.</p>
<p><em>Recomandat pentru interior, în zone ferite de lovituri directe. Pentru rezistență mecanică mai mare alege WT10 sau WT17 din polimer dur.</em></p>''')

# ---------------------------------------------------------------- PLINTE
add(cod='FL9', rub='plinte', tip='Plintă decorativă',
titlu='Plintă decorativă NMC Wallstyl FL9, polimer dur, 100 x 8 mm, 2 m, albă, vopsibilă',
scurt='Plintă minimalistă extra-subțire, de doar 8 mm grosime și 100 mm înălțime, aproape la nivel cu peretele. Polimer dur rezistent la șocuri și apă, albă, bară de 2 m.',
kw=['plinta subtire','plinta minimalista','plinta alba','plinta polimer dur','plinta parchet','plinta moderna','NMC FL9','Wallstyl FL9'],
body='''<h2>FL9: plinta care aproape dispare</h2>
<p>În interioarele minimaliste, plinta ideală e cea pe care abia o observi. <strong>Plinta Wallstyl FL9</strong> are doar 8 mm grosime și 100 mm înălțime: o bandă albă, plată, care iese foarte puțin din perete și lasă pardoseala și pereții să fie protagoniști. E răspunsul elegant la plintele groase, de lemn sau MDF, care „taie” camera.</p>
<h3>De ce FL9</h3>
<ul>
<li><strong>Profil ultra-plat:</strong> lasă mobilierul să stea foarte aproape de perete.</li>
<li><strong>Înălțime de 100 mm:</strong> protejează peretele de aspirator, mop și pantofi, fără să arate masiv.</li>
<li><strong>Polimer dur:</strong> rezistă la apă și șocuri și nu se umflă ca MDF-ul la contactul cu umezeala.</li>
<li><strong>Fața dreaptă:</strong> o poți vopsi în culoarea peretelui pentru efect „flush” sau o poți lăsa albă pentru contrast.</li>
</ul>
<h3>Potrivire perfectă cu</h3>
<p>Parchet lemn, parchet laminat, LVT, plăci ceramice de format mare, microciment. Interioare scandinave, japandi, minimaliste și contemporane.</p>
<h3>Montaj</h3>
<p>Se lipește direct pe perete cu <strong>Adefix</strong>, fără șuruburi sau cuie. Îmbinările și colțurile la 45° se fac cu <strong>Adefix Plus</strong>. Suprafața preamorsată se vopsește cu vopsea pe bază de apă.</p>''')

add(cod='FL1', rub='plinte', tip='Plintă decorativă',
titlu='Plintă decorativă NMC Wallstyl FL1, polimer dur, 80 x 13 mm, 2 m, albă, vopsibilă',
scurt='Plintă albă din polimer dur, 80 x 13 mm, cu muchie superioară rotunjită și canal pentru cabluri. Rezistentă la apă și lovituri, ideală la parchet. Bară de 2 m.',
kw=['plinta alba','plinta parchet','plinta polimer dur','plinta mascare cabluri','plinta decorativa','plinta rezistenta la apa','NMC FL1','Wallstyl FL1'],
body='''<h2>FL1: plinta albă care se potrivește oricărei case</h2>
<p>Dacă ai nevoie de o singură plintă pentru toată locuința, <strong>Wallstyl FL1</strong> e alegerea sigură. Înălțimea de 80 mm, grosimea de 13 mm și muchia superioară ușor rotunjită o fac discretă în interioarele moderne și suficient de elegantă pentru cele clasice. E unul dintre cele mai apreciate profile NMC, tocmai pentru că funcționează peste tot.</p>
<h3>De ce FL1</h3>
<ul>
<li><strong>Canal pentru cabluri:</strong> spatele profilului ascunde cablurile subțiri (TV, internet, boxe) fără canal separat.</li>
<li><strong>Polimer dur HDPS:</strong> nu se umflă la apă și nu se ciobește la lovituri. Este o alternativă durabilă la MDF.</li>
<li><strong>Preamorsată:</strong> o vopsești în alb, în culoarea ușilor sau în culoarea peretelui.</li>
<li><strong>Montaj fără găuri:</strong> lipire cu adeziv, fără dibluri și fără praf.</li>
</ul>
<h3>Pentru ce pardoseli</h3>
<p>Parchet, laminat, vinil (SPC/LVT), gresie și plăci ceramice, mochetă. Potrivită pentru apartamente, case, birouri și spații comerciale.</p>
<h3>Montaj</h3>
<p>Aplică <strong>Adefix</strong> pe spatele plintei, în zona de contact cu peretele, și presează. Colțurile se taie la 45° și se lipesc cu <strong>Adefix Plus</strong>. Rosturile se chituiesc cu Adefix înainte de vopsire.</p>
<p><em>Pentru pereți curbi există varianta flexibilă FL1 Flex, cu aceeași formă și aceleași dimensiuni, deci cele două se pot îmbina fără diferențe vizibile.</em></p>''')

add(cod='FD2', rub='plinte', tip='Plintă decorativă',
titlu='Plintă decorativă înaltă NMC Wallstyl FD2, polimer dur, 110 x 15 mm, 2 m, albă, vopsibilă',
scurt='Plintă înaltă din polimer dur, 110 x 15 mm, cu linie decorativă fină și canal pentru cabluri. Protejează peretele și dă greutate vizuală camerelor mari. Bară de 2 m.',
kw=['plinta inalta','plinta alba 11 cm','plinta polimer dur','plinta parchet','plinta mascare cabluri','plinta moderna','NMC FD2','Wallstyl FD2'],
body='''<h2>FD2: plinta înaltă care ancorează camera</h2>
<p>În livingurile mari, cu tavane înalte, o plintă joasă arată neterminată. <strong>Plinta Wallstyl FD2</strong>, de 110 mm înălțime, dă baza vizuală de care camera are nevoie. Fața dreaptă e marcată de o linie fină, aproape de muchia superioară: un detaliu discret care îi dă caracter fără să încarce.</p>
<h3>De ce FD2</h3>
<ul>
<li><strong>Înălțime generoasă:</strong> 11 cm care protejează eficient peretele și echilibrează vizual camerele mari.</li>
<li><strong>Canal pentru cabluri:</strong> ascunde cablurile subțiri de-a lungul pereților.</li>
<li><strong>Polimer dur:</strong> rezistă la apă, la șocuri și la curățenia zilnică.</li>
<li><strong>Linie contemporană:</strong> merge cu uși înalte, cu tocuri late și cu pardoseli din lemn masiv sau plăci mari.</li>
</ul>
<h3>Proiecte potrivite</h3>
<p>Case, apartamente cu tavane înalte, spații de birouri, hoteluri și restaurante. Arată foarte bine vopsită în aceeași culoare cu peretele, în interioare monocrome.</p>
<h3>Montaj</h3>
<p>Lipire pe perete cu <strong>Adefix</strong>, îmbinări cu <strong>Adefix Plus</strong>, finisare cu Adefix. Nu necesită șuruburi. Profilul preamorsat se vopsește cu vopsea pe bază de apă.</p>
<p><em>Pentru o plintă cu canal LED integrat, vezi IL10. Pentru profil extra-plat, vezi FL9.</em></p>''')

# ---------------------------------------------------------------- BRÂURI
add(cod='WD2', rub='brauri', tip='Brâu decorativ / plintă',
titlu='Brâu decorativ perete NMC Wallstyl WD2, polimer dur, 70 x 15 mm, 2 m, alb, vopsibil',
scurt='Profil plat versatil din polimer dur, 70 x 15 mm: brâu de perete, plintă sau ramă pentru caroiaje moderne. Canal pentru cabluri, alb, preamorsat, bară de 2 m.',
kw=['brau decorativ perete','brau polimer dur','profil decorativ plat','caroiaje moderne','plinta 7 cm','protectie perete scaune','NMC WD2','Wallstyl WD2'],
body='''<h2>WD2: un profil, trei roluri</h2>
<p><strong>Profilul Wallstyl WD2</strong> are o formă plată, cu muchii nete, de 70 x 15 mm. Simplitatea îl face cel mai versatil profil din gamă. Montat la circa 80 cm de pardoseală, devine <strong>brâu</strong> care protejează peretele de spătarele scaunelor. Montat jos, e o <strong>plintă</strong> modernă. Așezat în dreptunghiuri, creează <strong>caroiaje geometrice</strong> contemporane, foarte căutate acum în dormitoare și livinguri.</p>
<h3>Avantaje</h3>
<ul>
<li><strong>Protecție reală:</strong> în sufragerii și bucătării, oprește urmele lăsate de scaune pe perete.</li>
<li><strong>Canal pentru cabluri:</strong> ascunde cablurile subțiri care traversează camera.</li>
<li><strong>Polimer dur:</strong> rezistent la șocuri, la umezeală și la UV.</li>
<li><strong>Design simetric și curat:</strong> potrivit în interioare contemporane, minimaliste și modern-elegante.</li>
</ul>
<h3>Idee de amenajare</h3>
<p>Vopsește peretele de sub brâu într-o nuanță mai închisă decât cel de deasupra. Brâul WD2, vopsit în culoarea zonei de jos, devine linia care unește cele două tonuri. Este un efect de lambriu modern, obținut fără panouri.</p>
<h3>Montaj</h3>
<p>Se lipește cu <strong>Adefix</strong>, iar îmbinările se fac cu <strong>Adefix Plus</strong>. Pentru caroiaje, taie colțurile la 45° cu o cutie de tăiere. Vopsire cu vopsea pe bază de apă.</p>
<p><em>Pentru pereți curbi, alege WD2 Flex, cu același profil.</em></p>''')

add(cod='WD4', rub='brauri', tip='Brâu decorativ',
titlu='Brâu decorativ perete NMC Wallstyl WD4, polimer dur, 58 x 12 mm, 2 m, alb, vopsibil',
scurt='Brâu plat, fin, din polimer dur, 58 x 12 mm, pentru caroiaje geometrice, panouri de perete și treceri între culori. Alb, preamorsat, bară de 2 m.',
kw=['brau decorativ','brau perete plat','caroiaje perete','panouri decorative perete','profil decorativ alb','NMC WD4','Wallstyl WD4'],
body='''<h2>WD4: geometrie fină pentru pereți cu personalitate</h2>
<p><strong>Brâul Wallstyl WD4</strong> e varianta mai suplă a profilelor plate. Are 58 mm înălțime și doar 12 mm grosime. E proporția ideală pentru <strong>caroiaje și panouri de perete</strong> în stil modern: dreptunghiuri curate, fără ornamente, care dau textură peretelui doar prin lumină și umbră.</p>
<h3>De ce WD4</h3>
<ul>
<li><strong>Proporție echilibrată:</strong> destul de lat cât să se vadă, destul de subțire cât să nu încarce.</li>
<li><strong>Polimer dur de înaltă densitate:</strong> muchii drepte, suprafață netedă, rezistență la umezeală și lovituri.</li>
<li><strong>Ușor de lucrat:</strong> se taie precis și se îmbină fără rosturi vizibile după chituire.</li>
<li><strong>Orice culoare:</strong> preamorsat, gata pentru vopsea fără solvenți.</li>
</ul>
<h3>Proiecte în care strălucește</h3>
<p>Peretele din spatele patului, cu panouri dreptunghiulare vopsite ton-pe-ton. Holuri cu caroiaje repetitive. Pereți de living cu zonă TV încadrată. Spații comerciale și birouri care au nevoie de un fundal elegant, dar neutru.</p>
<h3>Montaj</h3>
<p>Desenează caroiajul cu nivelă și creion, lipește profilele cu <strong>Adefix</strong> și îmbină colțurile la 45° cu <strong>Adefix Plus</strong>. După uscare, chituiește rosturile cu Adefix și vopsește tot peretele, inclusiv profilele, în aceeași nuanță.</p>''')

add(cod='WL3', rub='brauri', tip='Brâu decorativ',
titlu='Brâu decorativ perete NMC Wallstyl WL3, polimer dur, 38 x 16 mm, 2 m, alb, vopsibil',
scurt='Brâu clasic din polimer dur, 38 x 16 mm, cu profil curbat elegant, pentru chenare de perete, caroiaje și treceri între culori. Alb, preamorsat, bară de 2 m.',
kw=['brau decorativ perete','bagheta perete','chenare perete','caroiaje clasice','brau polimer dur','profil decorativ clasic','NMC WL3','Wallstyl WL3'],
body='''<h2>WL3: profilul clasic pentru chenare de perete</h2>
<p><strong>Brâul Wallstyl WL3</strong> are un profil curbat, cu trecere moale de la muchie la perete, așa cum îl recunoști în apartamentele pariziene și în casele clasice. La 38 x 16 mm e suficient de fin pentru <strong>chenare de perete</strong> și destul de prezent pentru un brâu orizontal care împarte peretele în două.</p>
<h3>De ce WL3</h3>
<ul>
<li><strong>Linie clasică autentică:</strong> curba profilului prinde lumina și creează umbre fine.</li>
<li><strong>Polimer dur:</strong> mai rezistent decât polistirenul expandat și stabil la umezeală, fără să crape în timp.</li>
<li><strong>Perfect pentru chenare:</strong> se taie la 45° și se îmbină curat, fără deformări.</li>
<li><strong>Vopsibil în orice nuanță:</strong> alb pe alb, ton pe ton sau în contrast.</li>
</ul>
<h3>Inspirație</h3>
<p>Chenare dreptunghiulare repetate pe pereții dormitorului, vopsite în aceeași culoare cu peretele, pentru efect „haussmannian”. Brâu la 90 cm în sufragerie, cu vopsea mai închisă dedesubt. Rame decorative în jurul oglinzilor și tablourilor.</p>
<h3>Montaj</h3>
<p>Lipire cu <strong>Adefix</strong>, îmbinări cu <strong>Adefix Plus</strong>, chituire cu Adefix. Vopsea recomandată: pe bază de apă, fără solvenți.</p>''')

add(cod='WL11', rub='brauri', tip='Brâu / baghetă decorativă',
titlu='Baghetă decorativă perete NMC Wallstyl WL11, polimer dur, 49 x 15 mm, 2 m, albă, vopsibilă',
scurt='Baghetă de perete din polimer dur, 49 x 15 mm, cu profil arhitectural rafinat, pentru separarea a două culori sau texturi și pentru detalii clasice. Albă, bară de 2 m.',
kw=['bagheta perete','brau perete','lambriu vopsit','separare culori perete','profil decorativ perete','chair rail','NMC WL11','Wallstyl WL11'],
body='''<h2>WL11: linia care împarte peretele cu eleganță</h2>
<p>Peretele bicolor, mai închis jos și mai deschis sus, e una dintre cele mai puternice tendințe de amenajare. Trecerea dintre culori are nevoie însă de o linie fermă. <strong>Bagheta Wallstyl WL11</strong>, de 49 x 15 mm, are un profil arhitectural cu caneluri fine: e linia care face ca acest efect să arate gândit de un designer, nu improvizat.</p>
<h3>De ce WL11</h3>
<ul>
<li><strong>Profil rafinat:</strong> crestăturile fine dau adâncime fără să încarce.</li>
<li><strong>Polistiren de înaltă densitate (HDPS):</strong> rezistent la impact, durabil și rezistent la apă.</li>
<li><strong>Multifuncțională:</strong> brâu orizontal, baghetă sub ferestre, ramă de panou sau listelă intermediară.</li>
<li><strong>Preamorsată:</strong> gata pentru vopsele acrilice fără solvent.</li>
</ul>
<h3>Cum o folosești</h3>
<p>Montată la aproximativ o treime din înălțimea peretelui, separă zona inferioară, vopsită sau tapetată, de cea superioară. Pe holuri protejează peretele de bagaje și genți. În dormitoare, deasupra tăbliei patului, creează un „lambriu” fără panouri de lemn. Se combină armonios cu alte profile Wallstyl.</p>
<h3>Montaj</h3>
<p>Se aplică cu adeziv continuu <strong>Adefix</strong> direct pe perete, iar îmbinările se fac cu <strong>Adefix Plus</strong>. Trasează linia cu nivela laser pentru un rezultat perfect drept.</p>''')

add(cod='WL7', rub='brauri', tip='Baghetă decorativă',
titlu='Baghetă decorativă perete NMC Wallstyl WL7, polimer dur, 25 x 13 mm, 2 m, albă, vopsibilă',
scurt='Baghetă fină din polimer dur, 25 x 13 mm, cu profil clasic, pentru chenare mici, rame, uși și mobilier. Rezistentă, albă, preamorsată, bară de 2 m.',
kw=['bagheta decorativa','bagheta perete','chenare mici perete','bagheta usi','bagheta mobilier','profil decorativ subtire','NMC WL7','Wallstyl WL7'],
body='''<h2>WL7: detaliul fin care rafinează o cameră</h2>
<p>Nu orice perete are nevoie de profile mari. Uneori diferența o face un detaliu delicat. <strong>Bagheta Wallstyl WL7</strong>, de numai 25 x 13 mm, are profilul curb al brâurilor clasice, la scară mică. E ideală pentru chenare în camere mici, pentru rame duble (un chenar interior în altul mai mare) și pentru decorarea ușilor sau a fronturilor de mobilier.</p>
<h3>Unde o folosești</h3>
<ul>
<li><strong>Chenare duble:</strong> în interiorul unui chenar din WL3 sau Z10, pentru efect de boiserie.</li>
<li><strong>Uși plane:</strong> transformă o ușă simplă într-una cu panouri clasice.</li>
<li><strong>Mobilier:</strong> dulapuri, comode, tăblii de pat și fronturi de bucătărie.</li>
<li><strong>Camere mici:</strong> holuri, băi, dressinguri, unde profilele mari ar încărca.</li>
</ul>
<h3>De ce polimer dur</h3>
<p>La profilele subțiri, materialul contează. Polimerul dur Wallstyl e rigid, nu se rupe la manevrare și păstrează linia dreaptă. Rezistă la umezeală, așa că poate fi montat și în băi sau bucătării. Vine preamorsat, gata de vopsit.</p>
<h3>Montaj</h3>
<p>Se lipește cu <strong>Adefix</strong>, iar îmbinările se fac cu <strong>Adefix Plus</strong>. Cutia de tăiere la unghi asigură colțuri perfecte de 45°. Vopsire cu vopsea pe bază de apă.</p>''')

add(cod='Z13', rub='brauri', tip='Brâu decorativ',
titlu='Brâu decorativ perete NMC Arstyl Z13, poliuretan, 80 x 22 mm, 2 m, alb, vopsibil',
scurt='Brâu lat din poliuretan, 80 x 22 mm, cu profil clasic în trepte și spațiu pentru cabluri subțiri. Protejează peretele de spătarele scaunelor. Alb, bară de 2 m.',
kw=['brau decorativ poliuretan','brau perete lat','protectie perete scaune','chair rail','brau clasic','profil decorativ poliuretan','NMC Z13','Arstyl Z13'],
body='''<h2>Z13: brâul clasic generos, cu rol de protecție</h2>
<p><strong>Brâul Arstyl Z13</strong> are 80 mm înălțime și un profil clasic construit din trepte și curbe. E piesa care dă unei sufragerii sau unui hol aerul unei case cu istorie. Montat de regulă la circa 80 cm de pardoseală, nu e doar decorativ: oprește spătarele scaunelor să lase urme pe perete și ascunde cabluri subțiri care traversează camera.</p>
<h3>De ce Z13</h3>
<ul>
<li><strong>Poliuretan Arstyl:</strong> detaliu fin, muchii precise, greutate mică și stabilitate în timp.</li>
<li><strong>Rezistent la umezeală și șocuri:</strong> potrivit în zonele de trafic intens.</li>
<li><strong>Funcțional:</strong> spatele profilului permite trecerea cablurilor subțiri.</li>
<li><strong>Prezență decorativă:</strong> lățimea de 80 mm se vede de la distanță și structurează peretele.</li>
</ul>
<h3>Inspirație de amenajare</h3>
<p>Zona de sub brâu vopsită într-un verde sau albastru profund, zona de deasupra într-un ivoriu cald, iar brâul în culoarea de jos. Pe scări, urmând linia treptelor. În restaurante și săli de evenimente, ca protecție elegantă a pereților.</p>
<h3>Montaj</h3>
<p>Lipire cu <strong>Adefix</strong>, îmbinări cu <strong>Adefix Plus</strong>, chituire cu Adefix. Vopsea recomandată: pe bază de apă.</p>
<p><em>Pentru pereți curbi există Z13 Flex, cu profil identic.</em></p>''')

add(cod='Z10', rub='brauri', tip='Brâu decorativ',
titlu='Brâu decorativ perete NMC Arstyl Z10, poliuretan, 38 x 18 mm, 2 m, alb, pentru chenare',
scurt='Brâu clasic din poliuretan, 38 x 18 mm, profilul de bază pentru chenare de perete, compatibil cu colțarele decorative Arstyl Z101–Z104. Alb, preamorsat, bară de 2 m.',
kw=['brau poliuretan','chenare perete','bagheta chenare','caroiaje clasice','profil pentru coltare','boiserie','NMC Z10','Arstyl Z10'],
body='''<h2>Z10: baza chenarelor clasice de perete</h2>
<p>Chenarele de perete sunt cel mai rapid mod de a transforma o cameră banală într-una cu aer aristocratic. <strong>Brâul Arstyl Z10</strong> e profilul gândit pentru asta. Are 38 x 18 mm, o curbă clasică simplă și elegantă și, mai ales, colțare decorative dedicate: <strong>Z101, Z102, Z103 și Z104</strong>, care se îmbină perfect cu el.</p>
<h3>De ce Z10</h3>
<ul>
<li><strong>Sistem complet:</strong> profil drept plus colțare ornamentale potrivite exact pe secțiunea lui.</li>
<li><strong>Fără colțuri tăiate la 45°:</strong> folosind colțare, chenarul se închide rapid și fără greșeli de tăiere.</li>
<li><strong>Poliuretan:</strong> detaliu fin, rezistență la umezeală și la șocuri, stabilitate dimensională.</li>
<li><strong>Versatil:</strong> poate fi folosit și singur, ca brâu orizontal.</li>
</ul>
<h3>Cum creezi un chenar</h3>
<p>Alege colțarul: Z101 pentru un colț ornamentat bogat sau Z103 pentru un colț curbat, mai discret. Așază câte un colțar în fiecare colț al chenarului și unește-le cu bare Z10 tăiate drept, la lungimea dorită. Rezultatul e o boiserie clasică, realizată în câteva ore.</p>
<h3>Montaj</h3>
<p>Se lipește cu <strong>Adefix</strong>, iar îmbinările cu colțarele se fac cu <strong>Adefix Plus</strong>. Rosturile se chituiesc cu Adefix. La final, vopsește profilele și peretele cu vopsea pe bază de apă.</p>''')

# ---------------------------------------------------------------- FLEX
add(cod='FL1Flex', rub='flex', tip='Plintă flexibilă',
titlu='Plintă flexibilă NMC Wallstyl FL1 Flex, poliuretan, 80 x 13 mm, 2 m, albă, pentru pereți curbi',
scurt='Plintă flexibilă din poliuretan pentru pereți curbi, coloane și nișe rotunjite. Formă identică cu plinta FL1, deci se îmbină fără diferențe. 80 x 13 mm, albă, 2 m.',
kw=['plinta flexibila','plinta pereti curbi','plinta poliuretan','plinta coloana','plinta rotunda','plinta alba flexibila','NMC FL1 Flex','Wallstyl FL1 Flex'],
body='''<h2>FL1 Flex: plinta care urmează curba peretelui</h2>
<p>Pereții curbi, coloanele și nișele rotunjite sunt superbi, până când trebuie montată plinta. Plintele rigide se rup, se crapă sau lasă goluri. <strong>Plinta Wallstyl FL1 Flex</strong> e fabricată din poliuretan flexibil și se mulează pe curbă, păstrând aceeași linie ca pe peretele drept.</p>
<h3>De ce FL1 Flex</h3>
<ul>
<li><strong>Pereche perfectă cu FL1:</strong> forma și dimensiunile, 80 x 13 mm, sunt identice cu plinta rigidă FL1. Folosești FL1 pe porțiunile drepte și FL1 Flex pe cele curbe, fără nicio diferență vizibilă.</li>
<li><strong>Poliuretan flexibil:</strong> se îndoaie fără să se deformeze sau să se fisureze.</li>
<li><strong>Rezistentă:</strong> la umezeală, la UV și la loviturile de zi cu zi.</li>
<li><strong>Albă, mată, preamorsată:</strong> gata de vopsit în orice culoare.</li>
</ul>
<h3>Unde e indispensabilă</h3>
<p>Pereți curbi de living, scări în spirală, coloane, golfuri de ferestre (bow window), băi cu pereți rotunjiți, recepții și spații comerciale cu arhitectură organică.</p>
<h3>Montaj</h3>
<p>Aclimatizează profilul în încăpere înainte de montaj. Aplică <strong>Adefix</strong> pe toată lungimea și presează progresiv pe curbă, susținând profilul până la priză. Îmbinarea cu plinta rigidă FL1 se face cu <strong>Adefix Plus</strong>. Vopsire cu vopsea pe bază de apă.</p>''')

add(cod='WD2FLEX', rub='flex', tip='Profil flexibil (plintă / brâu)',
titlu='Profil decorativ flexibil NMC WD2 Flex, poliuretan, 70 x 15 mm, 2 m, alb, plintă sau brâu curb',
scurt='Profil plat flexibil din poliuretan, 70 x 15 mm: plintă, brâu sau caroiaj pe pereți curbi. Versiunea flexibilă a WD2, cu care se îmbină perfect. Alb, bară de 2 m.',
kw=['profil flexibil','plinta flexibila','brau flexibil','profil pereti curbi','caroiaje curbe','plinta poliuretan flexibila','NMC WD2 Flex'],
body='''<h2>WD2 Flex: linii curate și pe pereții curbi</h2>
<p><strong>Profilul WD2 Flex</strong> e versiunea flexibilă, din poliuretan, a profilului plat WD2 Wallstyl. Are aceeași formă geometrică, cu linii curate și muchii nete, la 70 x 15 mm. Diferența e că se îndoaie: îl poți folosi ca <strong>plintă, brâu sau ramă de caroiaj</strong> pe pereți rotunjiți, coloane, nișe și arcade.</p>
<h3>De ce WD2 Flex</h3>
<ul>
<li><strong>Continuitate perfectă:</strong> se îmbină cu WD2 rigid fără trepte sau diferențe de profil.</li>
<li><strong>Trei utilizări:</strong> plintă, brâu de protecție sau element de caroiaj.</li>
<li><strong>Poliuretan flexibil:</strong> urmează curbele fără să se rupă și fără să lase goluri.</li>
<li><strong>Design actual:</strong> formă geometrică puternică, potrivită pentru arhitectura modernă cu linii organice.</li>
</ul>
<h3>Exemple de utilizare</h3>
<p>Plintă continuă în jurul unui perete curb de living. Brâu care urmează un perete semicircular de hol. Caroiaje cu colțuri rotunjite sau arcade decorative în dormitoare și spații de retail.</p>
<h3>Montaj</h3>
<p>Aclimatizează profilul în încăpere înainte de montaj. Lipește-l cu <strong>Adefix</strong>, fixând curba până la priza adezivului. Îmbinările se fac cu <strong>Adefix Plus</strong>, iar finisarea cu Adefix. Vopsire cu vopsea pe bază de apă.</p>''')

add(cod='Z13Flex', rub='flex', tip='Brâu flexibil',
titlu='Brâu decorativ flexibil NMC Arstyl Z13 Flex, poliuretan, 80 x 22 mm, 2 m, alb, pentru pereți curbi',
scurt='Brâu clasic flexibil din poliuretan, 80 x 22 mm, pentru pereți curbi, arcade și coloane. Profil identic cu Z13, permite cabluri subțiri. Alb, preamorsat, 2 m.',
kw=['brau flexibil','brau pereti curbi','profil flexibil poliuretan','chair rail flexibil','brau clasic curb','NMC Z13 Flex','Arstyl Z13 Flex'],
body='''<h2>Z13 Flex: brâul clasic, acum și pe curbe</h2>
<p>Un brâu clasic întrerupt brusc la începutul unui perete curb strică toată compoziția. <strong>Brâul Arstyl Z13 Flex</strong> rezolvă problema. Are exact profilul brâului Z13, cu trepte și curbe clasice la 80 x 22 mm, dar e realizat din poliuretan flexibil, care se mulează pe pereți rotunjiți, coloane și golfuri.</p>
<h3>De ce Z13 Flex</h3>
<ul>
<li><strong>Linie continuă:</strong> se îmbină cu Z13 rigid fără nicio diferență de formă.</li>
<li><strong>Protecție și funcționalitate:</strong> ferește peretele de spătarele scaunelor și ascunde cablurile subțiri.</li>
<li><strong>Calitate Arstyl:</strong> poliuretan de densitate ridicată, cu detaliu fin și rezistență la umezeală.</li>
<li><strong>Gata de vopsit:</strong> preamorsat din fabrică, se vopsește cu vopsea pe bază de apă.</li>
</ul>
<h3>Unde îl folosești</h3>
<p>Sufragerii cu perete curb, holuri semicirculare, case de scară rotunde, restaurante și săli de evenimente cu arhitectură clasică sau colonade.</p>
<h3>Montaj</h3>
<p>Lasă profilul să se aclimatizeze în încăpere. Trasează linia de montaj, aplică <strong>Adefix</strong> și presează progresiv pe curbă, susținând până la priză. Îmbinările se fac cu <strong>Adefix Plus</strong>.</p>''')

# ---------------------------------------------------------------- COLȚARE
add(cod='Z101', rub='coltare', tip='Set colțare decorative (4 buc.)',
titlu='Set 4 colțare decorative ornamentale NMC Arstyl Z101, poliuretan, 200 x 200 mm, pentru brâu Z10',
scurt='Set de 4 colțare ornamentale din poliuretan, 200 x 200 mm, cu motiv clasic sculptat, pentru chenare de perete realizate cu brâul Arstyl Z10. Albe, vopsibile.',
kw=['coltare decorative','coltar ornamental','coltare chenare perete','coltar poliuretan','boiserie clasica','caroiaje perete','NMC Z101','Arstyl Z101'],
body='''<h2>Z101: colțul care transformă un chenar într-o boiserie</h2>
<p>Diferența dintre un simplu dreptunghi pe perete și o <strong>boiserie clasică</strong> stă în colțuri. <strong>Setul Arstyl Z101</strong> conține 4 colțare din poliuretan, de 200 x 200 mm, cu un motiv ornamental sculptat în relief, în spiritul decorațiunilor clasice franțuzești. Montate în colțurile unui chenar din brâu Z10, dau imediat peretelui aerul unui salon de palat.</p>
<h3>Ce primești</h3>
<ul>
<li><strong>4 colțare identice</strong>, câte unul pentru fiecare colț al unui chenar complet.</li>
<li><strong>Potrivire exactă cu brâul Z10</strong> (38 x 18 mm): profilul se îmbină direct cu capetele colțarului.</li>
<li><strong>Poliuretan turnat:</strong> ornamentul are relief detaliat, cu muchii fine, și e ușor și rezistent.</li>
<li><strong>Preamorsate:</strong> gata de vopsit cu vopsea acrilică pe bază de apă.</li>
</ul>
<h3>Idei de amenajare</h3>
<p>Chenare înalte pe peretele din spatele patului, vopsite ton pe ton. Sufragerii clasice cu chenare repetate pe toți pereții. Pentru un efect bogat, accentuează ornamentul cu o patină aurie sau argintie peste vopseaua de bază.</p>
<h3>Montaj</h3>
<p>Trasează chenarul cu nivela, lipește colțarele cu <strong>Adefix</strong>, apoi taie barele Z10 drept, la lungimea dintre colțare, și îmbină-le cu <strong>Adefix Plus</strong>. Rosturile se chituiesc cu Adefix înainte de vopsire.</p>
<p><em>Barele Z10 se vând separat. Variantă mai discretă: setul Z103.</em></p>''')

add(cod='Z103', rub='coltare', tip='Set colțare decorative (4 buc.)',
titlu='Set 4 colțare decorative curbate NMC Arstyl Z103, poliuretan, 145 x 145 mm, pentru brâu Z10',
scurt='Set de 4 colțare din poliuretan, 145 x 145 mm, cu colț curbat spre interior, pentru chenare de perete elegante cu brâul Arstyl Z10. Albe, preamorsate, vopsibile.',
kw=['coltare decorative','coltar curbat','coltare chenare','coltar poliuretan','chenare perete moderne','caroiaje','NMC Z103','Arstyl Z103'],
body='''<h2>Z103: chenare clasice cu linie curată</h2>
<p>Nu orice interior cere ornamente sculptate. <strong>Setul Arstyl Z103</strong> are 4 colțare de 145 x 145 mm, în care profilul brâului Z10 se curbează elegant spre interiorul chenarului. Rezultatul e un colț rotunjit invers, cu aer neoclasic, dar fără motive florale. E alegerea potrivită pentru interioare „modern classic”, unde chenarele trebuie să fie rafinate, nu opulente.</p>
<h3>De ce Z103</h3>
<ul>
<li><strong>Design echilibrat:</strong> colțul curbat dă ritm chenarului fără să-l încarce.</li>
<li><strong>Compatibil cu brâul Z10:</strong> secțiunea se continuă perfect în bara dreaptă.</li>
<li><strong>Dimensiune compactă:</strong> 145 mm, potrivită pentru chenare mici și medii, uși și panouri de mobilier.</li>
<li><strong>Poliuretan de calitate:</strong> ușor, rezistent, cu suprafață netedă, preamorsată.</li>
</ul>
<h3>Unde arată cel mai bine</h3>
<p>Pereți de living și dormitor în tonuri neutre, holuri, camere de copii, birouri elegante. Funcționează excelent cu cornișele Z19 sau WT10 și cu plinta FL1.</p>
<h3>Montaj</h3>
<p>Fixează colțarele cu <strong>Adefix</strong> în colțurile trasate, apoi completează laturile cu bare Z10 tăiate drept și îmbinate cu <strong>Adefix Plus</strong>. Chituiește rosturile cu Adefix și vopsește cu vopsea pe bază de apă.</p>
<p><em>Barele Z10 se vând separat. Pentru un colț ornamentat, vezi setul Z101.</em></p>''')
