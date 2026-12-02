#!/usr/bin/env python3
"""Pachet SEO pentru categoriile decoflair.ro al căror text era copiat de pe alt site (cu linkuri externe).

Strategie: conținut unic despre Deco&Flair; NMC apare doar ca furnizor („Deco&Flair, dealer autorizat NMC”),
fără linkuri spre alt domeniu. Doar linkuri interne decoflair.ro. Fără prețuri, stocuri sau date.

Rezultate în out/<slug>/: descriere.html, schema-faq.json, seo.md  +  out/SEO-TOATE-CATEGORIILE.md (tabel)
Rulare: python3 decoflair-seo-categorii/build.py
"""
import json, re
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"
S = "https://decoflair.ro/"
L = lambda slug, txt: f'<a href="{S}{slug}">{txt}</a>'
DEALER = "Ca <strong>dealer autorizat NMC</strong>, Deco&amp;Flair îți aduce produse originale, cu fișă tehnică și suport de specialitate"
CONTACT = ('<p><strong>Ai un proiect în minte?</strong> Sună la <a href="tel:+40765740280">0765 740 280</a> (luni–vineri, 07:30–16:00), '
           f'scrie-ne la <a href="mailto:office@decoflair.ro">office@decoflair.ro</a> sau cere o {L("consultanta-premium", "consultanță premium")} gratuită.</p>'
           '<p><em>Elevate your space. Define your style.</em></p>')

TAPET_TIPS = f"""<h2>Cum alegi și cum pui în valoare tapetul</h2>
<ol>
<li><strong>Un perete-vedetă.</strong> Tapetul cu personalitate arată cel mai bine pe un singur perete: în spatele canapelei, al patului sau al mesei.</li>
<li><strong>Încadrează-l.</strong> O {L("cornisa-decorativa-interior", "cornișă decorativă")} la tavan și o {L("plinta-polimer-decorativa", "plintă înaltă")} transformă peretele într-un tablou.</li>
<li><strong>Lumină indirectă.</strong> Un {L("profil-banda-led", "profil pentru bandă LED")} deasupra peretelui scoate în evidență textura și culoarea, mai ales seara.</li>
<li><strong>Calculează corect.</strong> Măsoară lățimea peretelui, împarte-o la lățimea rolei și adaugă rezerva pentru raportul de model. Consultanții noștri fac calculul gratuit.</li>
<li><strong>Montaj pe suport curat.</strong> Folosește un {L("adeziv-pentru-tapet", "adeziv pentru tapet")} potrivit vinilului greu și lucrează pe un perete uscat și uniform.</li>
</ol>"""

CATS = [
 dict(slug="dolce-gabbana", url="dolce-gabbana", h1="Tapet Dolce & Gabbana",
  title="Tapet Dolce & Gabbana – Panouri de Lux | Deco&Flair",
  desc="Tapet Dolce & Gabbana pentru living, dormitor și spații de lux: panouri 3 × 3 m, motive baroce și florale, suport textil lavabil. Consultanță gratuită.",
  kw=["tapet dolce gabbana", "tapet dolce & gabbana", "tapet de lux", "tapet baroc", "tapet floral", "panou tapet 3x3", "tapet designer italian"],
  body=None),  # folosește textul din decoflair-seo-dolce-gabbana (actualizat cu mențiunea de dealer)
 dict(slug="tapet-decori-decori", url="tapet-decori-decori", h1="Tapet Decori & Decori",
  title="Tapet Decori & Decori – Efect de Marmură | Deco&Flair",
  desc="Tapet italian Decori & Decori: colecțiile Carrara 3 și Carrara Best cu efect de marmură, vinil super-lavabil pentru living, dormitor și baie. Consultanță.",
  kw=["tapet decori decori", "tapet efect marmura", "tapet carrara", "tapet italian", "tapet vinil lavabil", "tapet premium"],
  body=f"""<p><strong>Tapetul Decori &amp; Decori</strong> aduce în casa ta eleganța marmurei italiene, fără greutatea, costul și șantierul piatrei naturale. Este alegerea celor care vor un perete cu aer de hotel de lux, într-o singură zi de montaj.</p>
<p>La Deco&amp;Flair am ales colecțiile Decori &amp; Decori pentru realismul texturilor și rezistența la utilizarea de zi cu zi. Fiecare model este ales de echipa noastră pentru calitatea imprimeului și durabilitatea suportului, iar consultanții Deco&amp;Flair te ajută să alegi nuanța potrivită camerei tale.</p>
<h2>Colecțiile Decori &amp; Decori din selecția Deco&amp;Flair</h2>
<h3>{L("tapet-carrara-best", "Carrara Best")}</h3>
<p>Cele mai apreciate modele cu efect de marmură: nervuri fine, nuanțe calde de crem, gri perlat și auriu, pentru interioare luminoase și rafinate.</p>
<h3>{L("tapet-carrara-3", "Carrara 3")}</h3>
<p>Interpretarea contemporană a marmurei: contraste mai puternice, tonuri reci și calde, potrivite pentru living-uri moderne, holuri și spații comerciale.</p>
<h2>De ce tapet cu efect de marmură</h2>
<ul>
<li><strong>Aspect de piatră naturală</strong>, la o fracțiune din greutatea și complexitatea montajului.</li>
<li><strong>Vinil super-lavabil</strong> (rolă de 1,06 × 10,05 m, 10,65 m²): se curăță cu perie moale, apă și detergent delicat.</li>
<li><strong>Potrivit și pentru spații intens folosite</strong>: holuri, băi cu ventilație bună, recepții, restaurante.</li>
</ul>
<h2>Unde arată cel mai bine</h2>
<p>În spatele patului, ca tăblie supradimensionată; pe peretele TV din living; în baie, în zona fără contact direct cu apa; în holul de intrare, unde prima impresie contează.</p>
{TAPET_TIPS}""",
  faq=[("Ce colecții include Decori & Decori?", "În selecția Deco&Flair găsești colecțiile Carrara Best și Carrara 3, ambele cu efect de marmură."),
       ("Se poate folosi tapetul cu efect de marmură în baie?", "Da, în zonele fără contact direct cu apa și într-o baie bine ventilată. Vinilul super-lavabil se curăță ușor."),
       ("Ce dimensiune are o rolă?", "Rolele au 1,06 × 10,05 m, adică aproximativ 10,65 m² per rolă. Dimensiunea exactă apare pe pagina fiecărui model."),
       ("Câte role îmi trebuie?", "Depinde de lățimea și înălțimea peretelui și de raportul de model. Consultanții Deco&Flair îți calculează gratuit necesarul.")]),
 dict(slug="tapet-carrara-best", url="tapet-carrara-best", h1="Tapet Carrara Best",
  title="Tapet Carrara Best – Marmură Italiană | Deco&Flair",
  desc="Tapet Carrara Best cu efect de marmură: nuanțe crem, gri și auriu, vinil super-lavabil, role de 10,65 m². Eleganță de hotel de lux pentru casa ta.",
  kw=["tapet carrara best", "tapet marmura", "tapet efect marmura", "tapet carrara", "tapet living elegant", "tapet dormitor lux"],
  body=f"""<p><strong>Tapetul Carrara Best</strong> este colecția-vedetă cu efect de marmură din selecția Deco&amp;Flair: nervuri fine, lumină caldă și o eleganță care nu se demodează. Transformă un perete simplu într-un fundal de hotel de lux, fără greutatea și costul marmurei naturale.</p>
<p>Colecția este produsă de casa italiană {L("tapet-decori-decori", "Decori &amp; Decori")}. La Deco&amp;Flair îți recomandăm nuanța potrivită luminii din cameră și te ajutăm cu necesarul de role.</p>
<h2>De ce Carrara Best</h2>
<ul>
<li><strong>Realism</strong>: texturile reproduc fidel desenul marmurei de Carrara.</li>
<li><strong>Paletă caldă</strong>: crem, nisip, gri perlat și accente aurii, ușor de combinat cu lemn, alamă și textile naturale.</li>
<li><strong>Vinil super-lavabil</strong>: rolă de 1,06 × 10,05 m (10,65 m²), întreținere simplă.</li>
</ul>
<h2>Idei de amenajare</h2>
<h3>Dormitor: tăblia de marmură</h3><p>Un perete Carrara Best în spatele patului, încadrat de o plintă înaltă și lumină indirectă, creează atmosfera unei suite de hotel.</p>
<h3>Living: peretele TV</h3><p>Marmura caldă echilibrează ecranul negru și dă profunzime camerei.</p>
<h3>Dining și hol</h3><p>Lângă o masă din lemn sau o consolă cu accente de alamă, tapetul devine piesa centrală.</p>
{TAPET_TIPS}
<p>Vezi și colecția {L("tapet-carrara-3", "Carrara 3")}, pentru o variantă cu contraste mai moderne.</p>""",
  faq=[("Tapetul Carrara Best arată ca marmura reală?", "Da, desenul și nuanțele reproduc fidel marmura de Carrara. Diferența se simte la atingere, nu la privire."),
       ("Cum se curăță?", "Vinilul super-lavabil se curăță cu o perie moale, apă și un detergent delicat."),
       ("Ce dimensiune are o rolă?", "1,06 × 10,05 m, adică aproximativ 10,65 m² per rolă."),
       ("Ce adeziv folosesc?", "Un adeziv pentru tapet de vinil greu, de exemplu gama WALLFIX CONTRACT Super Heavy din categoria Adeziv pentru tapet.")]),
 dict(slug="tapet-carrara-3", url="tapet-carrara-3", h1="Tapet Carrara 3",
  title="Tapet Carrara 3 – Marmură Contemporană | Deco&Flair",
  desc="Tapet Carrara 3 cu efect de marmură în variante moderne, calde și reci. Vinil super-lavabil, role de 10,65 m², ideal pentru living și hol. Vezi colecția.",
  kw=["tapet carrara 3", "tapet marmura modern", "tapet efect piatra", "tapet vinil", "tapet hol", "tapet living modern"],
  body=f"""<p><strong>Tapetul Carrara 3</strong> este interpretarea contemporană a marmurei italiene: contraste mai clare, nuanțe reci și calde și un aer de arhitectură modernă. Este alegerea potrivită pentru living-uri minimaliste, holuri și spații comerciale care vor să impresioneze.</p>
<p>Colecția face parte din gama {L("tapet-decori-decori", "Decori &amp; Decori")}. Consultanții Deco&amp;Flair îți recomandă modelul potrivit stilului și luminii din spațiul tău.</p>
<h2>Ce o face diferită</h2>
<ul>
<li><strong>Design actual</strong>: marmură cu caracter, de la gri grafit la alb cald.</li>
<li><strong>Vinil 430 g/m², super-lavabil</strong>: rezistent în zonele cu trafic, ușor de întreținut.</li>
<li><strong>Rolă de 1,06 × 10,05 m (10,65 m²)</strong>: mai puține îmbinări pe peretele tău.</li>
</ul>
<h2>Unde se potrivește</h2>
<p>Pe peretele TV, în holul de intrare, în birouri și recepții, în restaurante și showroom-uri. În combinație cu negru mat și lemn natural, creează un decor contemporan puternic.</p>
{TAPET_TIPS}
<p>Preferi o variantă mai caldă? Descoperă {L("tapet-carrara-best", "tapetul Carrara Best")}.</p>""",
  faq=[("Care e diferența dintre Carrara 3 și Carrara Best?", "Carrara Best are nuanțe calde și nervuri fine, pentru interioare clasic-elegante. Carrara 3 are contraste mai puternice și un aer mai modern."),
       ("Este potrivit pentru spații comerciale?", "Da. Vinilul de 430 g/m², super-lavabil, face față traficului din holuri, recepții și restaurante."),
       ("Ce dimensiune are o rolă?", "1,06 × 10,05 m, aproximativ 10,65 m² per rolă.")]),
 dict(slug="tapet-emiliana", url="tapet-emiliana", h1="Tapet Emiliana Parati",
  title="Tapet Emiliana Parati – Colecția Chromatic | Deco&Flair",
  desc="Tapet italian Emiliana Parati, colecția Chromatic: culori și texturi pentru interioare calde și moderne. Vinil super-lavabil, role 0,70 × 10,05 m.",
  kw=["tapet emiliana", "tapet emiliana parati", "tapet chromatic", "tapet italian", "tapet modern", "tapet texturat"],
  body=f"""<p><strong>Tapetul Emiliana Parati</strong> vine din tradiția italiană a tapetului de designer: culori bine echilibrate, texturi subtile și un rafinament discret. În selecția Deco&amp;Flair găsești colecția <strong>Chromatic</strong>, gândită pentru cei care vor un perete cu personalitate, dar fără excese.</p>
<p>Am ales colecția pentru echilibrul dintre culoare, textură și rezistență în utilizarea zilnică.</p>
<h2>Colecția Chromatic</h2>
<p>Modele uni și texturate, într-o gamă largă de nuanțe, ușor de combinat cu mobilier modern sau clasic. Sunt potrivite atât pentru un perete de accent, cât și pentru o cameră întreagă.</p>
<h2>Specificații</h2>
<ul>
<li><strong>Rolă de 0,70 × 10,05 m</strong> (aproximativ 7,035 m²).</li>
<li><strong>Vinil, aproximativ 380 g/m²</strong>, super-lavabil: perie moale, apă și detergent delicat.</li>
</ul>
<h2>Unde se potrivește</h2>
<p>Dormitoare și camere de copii, living-uri, birouri de acasă, holuri. Nuanțele calme ale colecției creează atmosfera unei case primitoare.</p>
{TAPET_TIPS}""",
  faq=[("Ce colecții Emiliana Parati găsesc la Deco&Flair?", "În acest moment, colecția Chromatic, cu modele uni și texturate în multe nuanțe."),
       ("Ce dimensiune are o rolă?", "0,70 × 10,05 m, aproximativ 7,035 m² per rolă."),
       ("Pot tapeta o cameră întreagă?", "Da. Nuanțele Chromatic sunt suficient de calme pentru toți pereții, nu doar pentru un perete de accent.")]),
 dict(slug="tapet-roberto-cavalli", url="tapet-roberto-cavalli", h1="Tapet Roberto Cavalli",
  title="Tapet Roberto Cavalli – Lux Italian | Deco&Flair",
  desc="Tapet Roberto Cavalli: animal print, motive grafice și texturi opulente, pe vinil super-lavabil. Colecția 8, role 1,06 × 10,05 m. Consultanță gratuită.",
  kw=["tapet roberto cavalli", "tapet animal print", "tapet de lux", "tapet italian", "tapet designer", "tapet living lux"],
  body=f"""<p><strong>Tapetul Roberto Cavalli</strong> aduce pe perete spiritul îndrăzneț al casei de modă florentine: animal print reinterpretat, motive grafice, texturi bogate și culori puternice. Este pentru cei care vor ca peretele să fie o declarație, nu un fundal.</p>
<p>La Deco&amp;Flair te ajutăm să alegi modelul care se potrivește camerei, fără să o încarce.</p>
<h2>Colecția disponibilă</h2>
<h3>{L("tapet-roberto-cavali-8", "Roberto Cavalli 8")}</h3>
<p>Cea mai recentă colecție din selecția noastră, cu modele de la neutru-sofisticat la statement, pe vinil super-lavabil de 430–450 g/m².</p>
<h2>Cum îl folosești fără să încarci camera</h2>
<ul>
<li><strong>Un singur perete</strong>, de preferat cel din spatele patului sau al canapelei.</li>
<li><strong>Restul camerei în tonuri neutre</strong>, extrase din model.</li>
<li><strong>Materiale nobile</strong>: catifea, piele, alamă, sticlă fumurie.</li>
</ul>
{TAPET_TIPS}""",
  faq=[("Ce colecție Roberto Cavalli găsesc la Deco&Flair?", "Colecția Roberto Cavalli 8, pe vinil super-lavabil, cu role de 1,06 × 10,05 m."),
       ("Se potrivește într-un apartament mic?", "Da, pe un singur perete-vedetă și cu restul camerei neutru. Un model mai discret din colecție funcționează și în spații mici."),
       ("Cum se întreține?", "Cu o perie moale, apă și un detergent delicat.")]),
 dict(slug="tapet-roberto-cavali-8", url="tapet-roberto-cavali-8", h1="Tapet Roberto Cavalli 8",
  title="Tapet Roberto Cavalli 8 – Colecția Nouă | Deco&Flair",
  desc="Colecția Roberto Cavalli 8: tapet de designer cu animal print, motive grafice și texturi bogate. Vinil 430–450 g/m², role de 10,65 m². Vezi modelele.",
  kw=["tapet roberto cavalli 8", "roberto cavalli 8", "tapet animal print", "tapet designer", "tapet vinil lux"],
  body=f"""<p><strong>Roberto Cavalli 8</strong> este cea mai recentă colecție de tapet a casei de modă italiene din selecția Deco&amp;Flair. Modelele merg de la texturi neutre și sofisticate până la animal print și grafică îndrăzneață, pentru interioare cu personalitate.</p>
<p>Echipa Deco&amp;Flair te ajută să alegi între modelele statement și texturile discrete ale colecției.</p>
<h2>Specificații</h2>
<ul>
<li><strong>Rolă de 1,06 × 10,05 m</strong> (aproximativ 10,65 m²).</li>
<li><strong>Vinil 430–450 g/m²</strong>, super-lavabil.</li>
</ul>
<h2>Cum alegi modelul potrivit</h2>
<h3>Pentru un perete statement</h3><p>Alege un model grafic sau animal print și păstrează restul camerei în tonuri calme.</p>
<h3>Pentru o cameră întreagă</h3><p>Alege texturile discrete ale colecției, care adaugă profunzime fără să domine.</p>
{TAPET_TIPS}
<p>Vezi toată gama {L("tapet-roberto-cavalli", "tapet Roberto Cavalli")} și celelalte {L("tapet-premium-design-interior", "colecții de tapet premium")}.</p>""",
  faq=[("Prin ce se diferențiază colecția 8?", "Este colecția cea mai nouă din selecția noastră, cu o gamă largă, de la texturi neutre la modele statement."),
       ("Ce dimensiune are o rolă?", "1,06 × 10,05 m, aproximativ 10,65 m²."),
       ("Ce adeziv folosesc?", "Un adeziv pentru vinil greu, de exemplu WALLFIX CONTRACT Super Heavy.")]),
 dict(slug="adeziv-pentru-tapet", url="adeziv-pentru-tapet", h1="Adeziv pentru tapet",
  title="Adeziv pentru Tapet de Vinil Greu – WALLFIX | Deco&Flair",
  desc="Adeziv pentru tapet WALLFIX CONTRACT Super Heavy, pentru tapet de vinil greu și designer. Ambalaje de 2,5, 5 și 10 kg. Sfaturi de montaj de la specialiști.",
  kw=["adeziv tapet", "adeziv tapet vinil", "adeziv tapet greu", "wallfix contract", "lipici tapet", "montaj tapet"],
  body=f"""<p>Un tapet de designer arată impecabil doar dacă este lipit corect. <strong>Adezivul pentru tapet</strong> potrivit ține îmbinările închise, nu lasă bule și nu pătează suprafața, chiar și în cazul vinilului greu.</p>
<p>În selecția Deco&amp;Flair găsești <strong>WALLFIX CONTRACT Super Heavy</strong>, un adeziv pentru tapet de vinil greu, disponibil în ambalaje de {L("wallfix-2-5", "2,5 kg")}, {L("wallfix-5", "5 kg")} și {L("wallfix-10", "10 kg")}. Îl recomandăm pentru colecțiile de tapet din selecția noastră.</p>
<h2>Pentru ce tipuri de tapet</h2>
<p>Pentru tapet de vinil greu și tapet de designer, precum colecțiile {L("tapet-carrara-best", "Carrara Best")}, {L("tapet-carrara-3", "Carrara 3")}, {L("tapet-roberto-cavalli", "Roberto Cavalli")} și {L("tapet-emiliana", "Emiliana Parati")}. Verifică întotdeauna recomandarea de pe eticheta rolei.</p>
<h2>Pașii unui montaj corect</h2>
<ol>
<li><strong>Pregătește peretele</strong>: curat, uscat, plan, fără praf. Pe suprafețe absorbante aplică o amorsă.</li>
<li><strong>Prepară adezivul</strong> conform instrucțiunilor de pe ambalaj și lasă-l să se omogenizeze.</li>
<li><strong>Aplică uniform</strong>, pe perete sau pe tapet, după tipul suportului.</li>
<li><strong>Așază fâșiile cap la cap</strong>, presează cu un șpaclu de tapet și îndepărtează imediat excesul.</li>
<li><strong>Lasă să se usuce</strong> fără curent și fără variații mari de temperatură.</li>
</ol>
<h2>Cât adeziv îți trebuie</h2>
<p>Consumul depinde de tipul tapetului și de absorbția peretelui. Pentru un calcul corect, spune-ne suprafața și modelul ales: te ajutăm gratuit.</p>""",
  faq=[("Ce adeziv folosesc pentru tapetul de vinil greu?", "Un adeziv special pentru vinil greu, precum WALLFIX CONTRACT Super Heavy."),
       ("Ce gramaj de ambalaj aleg?", "2,5 kg pentru un perete, 5 kg pentru o cameră, 10 kg pentru proiecte mari. Consumul exact depinde de tapet și de perete."),
       ("Trebuie amorsat peretele?", "Pe suprafețe absorbante sau proaspăt tencuite, da. O amorsă uniformizează absorbția și îmbunătățește aderența.")]),
 dict(slug="consumabile-profiluri-decorative", url="consumabile-profiluri-decorative", h1="Consumabile pentru profile decorative de exterior",
  title="Adezivi și Consumabile Profile Exterior ADRo | Deco&Flair",
  desc="Adeziv ADRO-FIX, kit de îmbinare ADRO-KIT, rășină ADRO-QUARTZ, amorsă ADRO-PRIME și vopsea ADRO-OPTIM: tot sistemul pentru profile de fațadă durabile.",
  kw=["adeziv profile exterior", "adro fix", "consumabile profile decorative", "adeziv polistiren exterior", "rasina chituire", "vopsea fatada"],
  body=f"""<p>O fațadă cu profile decorative rezistă ani buni doar dacă fiecare strat al sistemului este cel potrivit. În această categorie găsești <strong>consumabilele ADRo®</strong> pentru montajul și finisarea profilelor de exterior: lipire, îmbinare, chituire, amorsare și vopsire.</p>
<p>{DEALER}, iar echipa noastră îți spune exact ce produse și ce cantități îți trebuie pentru fațada ta.</p>
<h2>Sistemul complet, pas cu pas</h2>
<h3>1. Lipire: {L("adeziv-lipire-adro-fix-15-kg", "ADRO-FIX")}</h3><p>Adeziv pentru fixarea profilelor decorative de exterior pe fațadă, disponibil în ambalaje de 1,5 și 4 kg.</p>
<h3>2. Îmbinare: {L("adro-kit-a-b", "ADRO-KIT A+B")}</h3><p>Sistem bicomponent pentru îmbinările dintre profile, în ambalaje de 3 și 6 kg.</p>
<h3>3. Chituire: {L("rasina-adro-quartz", "ADRO-QUARTZ")}</h3><p>Rășină pentru chituirea și finisarea îmbinărilor, pentru un aspect continuu.</p>
<h3>4. Amorsare: {L("amorsa-adro-prime-1l", "ADRO-PRIME")}</h3><p>Amorsă pentru fațadă sau interior, aplicată înainte de vopsire, în 1 L sau 4 L.</p>
<h3>5. Vopsire: {L("vopsea-adro-optim-4-kg", "ADRO-OPTIM")}</h3><p>Vopsea lavabilă pentru fațadă, care protejează profilele și le dă culoarea finală.</p>
<h2>De ce contează să folosești același sistem</h2>
<p>Produsele dintr-un sistem sunt gândite să lucreze împreună: aderență, elasticitate și rezistență la UV, ploaie și îngheț. Combinațiile întâmplătoare de adezivi și vopsele sunt cauza cea mai frecventă a fisurilor și desprinderilor.</p>
<p>Alege profilele din categoria {L("profile-decorative-exterior", "profile decorative exterior")} și citește ghidul de montaj de pe {L("blog", "blogul Deco&amp;Flair")}.</p>""",
  faq=[("Ce adeziv folosesc pentru profilele de exterior?", "ADRO-FIX, adezivul destinat profilelor decorative de exterior."),
       ("Cu ce se chituiesc îmbinările?", "Cu rășina ADRO-QUARTZ, după fixarea profilelor și închiderea îmbinărilor cu ADRO-KIT."),
       ("Trebuie vopsite profilele?", "Da. După amorsare cu ADRO-PRIME, vopseaua ADRO-OPTIM le protejează și le dă culoarea finală."),
       ("Cât material îmi trebuie?", "Depinde de lungimea profilelor și de suprafață. Consultanții Deco&Flair calculează gratuit necesarul.")]),
 dict(slug="adezivi-profiluri-decorative", url="adezivi-profiluri-decorative", h1="Adezivi pentru profile decorative de interior",
  title="Adezivi Profile Decorative Interior – ADEFIX | Deco&Flair",
  desc="Adezivi pentru profile decorative de interior: ADEFIX pentru lipire, ADEFIX PLUS pentru îmbinări și ADRO-EPS pentru polistiren. Montaj curat, fără fisuri.",
  kw=["adeziv profile decorative", "adeziv cornisa", "adefix", "adeziv polistiren interior", "adeziv plinta", "adeziv baghete"],
  body=f"""<p>Cornișele, plintele, baghetele și chenarele arată impecabil doar dacă sunt lipite cu adezivul potrivit materialului. În această categorie găsești <strong>adezivii pentru profile decorative de interior</strong> pe care îi recomandăm la fiecare proiect Deco&amp;Flair.</p>
<p>Sunt adezivii pe care îi recomandăm și echipelor noastre de montaj.</p>
<h2>Ce adeziv alegi</h2>
<h3>Pentru lipire: {L("adeziv-lipire-adefix-310-ml", "ADEFIX 310 ml")}</h3><p>Adeziv pentru fixarea profilelor din poliuretan și polimer dur pe perete și tavan.</p>
<h3>Pentru îmbinări: {L("adeziv-imbinare-adefix-plus-290ml", "ADEFIX PLUS 290 ml")}</h3><p>Pentru lipirea capetelor și a colțurilor dintre profile, ca îmbinările să nu se deschidă în timp.</p>
<h3>Pentru polistiren: {L("adeziv-adro-eps-tub", "ADRO-EPS")}</h3><p>Adeziv pentru profilele din polistiren de interior, în tub de 280 ml sau ambalaje de 1,5 și 4 kg.</p>
<h2>Sfaturi de montaj</h2>
<ol>
<li>Lasă profilele să se aclimatizeze în cameră înainte de montaj.</li>
<li>Aplică adezivul pe ambele suprafețe de contact ale profilului.</li>
<li>Lipește capetele și colțurile cu adezivul de îmbinare, nu doar cu cel de lipire.</li>
<li>Îndepărtează excesul imediat, cu o cârpă umedă, apoi chituiește și vopsește.</li>
</ol>
<p>Găsești profilele în categoriile {L("cornisa-decorativa-interior", "cornișe decorative")}, {L("plinta-polimer-decorativa", "plinte")} și {L("chenare-decorative-perete", "chenare decorative")}.</p>""",
  faq=[("Ce adeziv folosesc pentru cornișe din poliuretan?", "ADEFIX pentru lipire și ADEFIX PLUS pentru îmbinări."),
       ("Și pentru profilele din polistiren?", "Adezivul ADRO-EPS, special pentru polistiren de interior."),
       ("De ce se deschid îmbinările în timp?", "De cele mai multe ori pentru că capetele nu au fost lipite cu adeziv de îmbinare. ADEFIX PLUS previne acest lucru.")]),
]


def write():
    OUT.mkdir(exist_ok=True)
    rows = []
    dg_body = (ROOT.parent / "decoflair-seo-dolce-gabbana/out/descriere-categorie.html").read_text(encoding="utf-8")
    for c in CATS:
        d = OUT / c["slug"]; d.mkdir(exist_ok=True)
        assert len(c["title"]) <= 60, (c["slug"], len(c["title"]))
        assert 110 <= len(c["desc"]) <= 155, (c["slug"], len(c["desc"]))
        if c["body"] is None:
            html = dg_body; faq = []
        else:
            faq = c["faq"]
            faq_html = "<h2>Întrebări frecvente</h2>" + "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in faq)
            html = '<div class="df-cat">' + c["body"] + faq_html + CONTACT + "</div>\n"
            schema = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
            (d / "schema-faq.json").write_text(json.dumps(schema, ensure_ascii=False, indent=2), encoding="utf-8")
            (d / "descriere.html").write_text(html, encoding="utf-8")
        assert "nmcromania" not in html and "NMC România" not in html
        h2 = [re.sub("<[^>]+>", "", x) for x in re.findall(r"<h2>(.*?)</h2>", html)]
        h3 = [re.sub("<[^>]+>", "", x) for x in re.findall(r"<h3>(.*?)</h3>", html)]
        words = len(re.sub("<[^>]+>", " ", html).split())
        md = f"""# {c['h1']} — https://decoflair.ro/{c['url']}

| Câmp | Valoare |
|---|---|
| H1 (Nume categorie) | {c['h1']} |
| Meta Title ({len(c['title'])} car.) | {c['title'].replace('|', chr(92)+'|')} |
| Meta Description ({len(c['desc'])} car.) | {c['desc']} |
| Keyword principal | {c['kw'][0]} |
| Keywords secundare | {', '.join(c['kw'][1:])} |
| URL (SEO keyword) | `{c['url']}` (păstrează-l) |
| Lungime text | ~{words} cuvinte |

## Structura
- H1: {c['h1']}
""" + "".join(f"- H2: {e(x)}\n" for x in h2) + "".join(f"  - H3: {e(x)}\n" for x in h3)
        (d / "seo.md").write_text(md, encoding="utf-8")
        rows.append((c, words))
    tab = "| URL | H1 | Meta Title | Meta Description | Keyword principal | Cuvinte |\n|---|---|---|---|---|---|\n"
    tab += "".join(f"| /{c['url']} | {c['h1']} | {c['title'].replace('|', chr(92)+'|')} | {c['desc']} | {c['kw'][0]} | {w} |\n" for c, w in rows)
    (OUT / "SEO-TOATE-CATEGORIILE.md").write_text("# Pachet SEO categorii decoflair.ro\n\n" + tab, encoding="utf-8")
    for c, w in rows:
        print(f"{c['slug']:36} title {len(c['title'])} desc {len(c['desc'])} words {w}")


if __name__ == "__main__":
    write()
