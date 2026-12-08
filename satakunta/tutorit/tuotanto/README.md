# Tutoritehtaan tuotantolinja 0.1

Ensimmäiset viisi aineprofiilia: äidinkieli, ruotsi, saksa, kuvataide ja historia. Perusaste tarkoittaa tässä vuosiluokkia 7–9. 10 OPS-tekstiä on jo poimittu arkistosta ja luettu takaisin GitHubista. 24 HVP-asiakirjan linkkiä ovat YTL:n kolmessa virallisessa tutkintokertojen hakemistossa. HVP-tekstejä ei ole vielä liitetty. Uusia tutoreita ei ole ajettu Geminissä.

## OPS-poiminta
Kloonaa genai-mafyke-repositorio paikallisesti. Siirry repojuureen ja aja:

```bash
python satakunta/tutorit/tuotanto/poimi_ops.py --repo . --out ./ops-poiminnat
```

Rajaukset ovat JSON-tiedostossa. Päivitä lähdeversio, sivurajat ja otsikot uuden OPS-version yhteydessä. Poiminta pysähtyy puuttuvaan rajaan; ei hiljaista tyhjää tiedostoa. Tarkista raportin sivumäärät ja tekstin sisältö, vertaa PDF:n otsikoihin ja taulukoihin. Erillinen Python-poimija on toteutettu samaa rajausperiaatetta käyttäen mutta sitä ei vielä ole ajettu arkistokloonilla; yllä olevat aineistot on poimittu GitHubin lähdetekstistä erillisellä eräajolla.

## HVP-muunnos yksityiseen käyttöön
Lataa vain sellaiset alkuperäiset HTML:t, joiden käsittelyyn ja suunniteltuun käyttötarkoitukseen on oikeus. Nimeä ne rekisterin mukaan, esim. 2026-09-22_HI_fi.html. Älä lisää salassa pidettäviä koesuorituksia, Examina-aineistoja tai kolmannen osapuolen suojattua sisältöä ilman oikeutta. Muunnin ei tarkista oikeuksia automaattisesti eikä julkaise mitään. Älä commitoi yksityistä tuloshakemistoa. 

```bash
pip install beautifulsoup4 markdownify
python satakunta/tutorit/tuotanto/muunna_hvp.py --input-dir ./omat-luvalliset-hvp-html --out ./yksityiset-hvp --confirm-rights
```

Tarkista käsin asiakirjan otsikko, lopullisuus, oikea koe, taulukot, kuvat/äänet, puuttuvat tehtävät, lainaukset ja mahdolliset muunnosvirheet. Muunnos jättää mediaelementit pois ja raportoi ne. Kielikokeen kuuntelutehtävää ei voi arvioida ilman tarvittavaa aineistoa. S2026 BB: hakutuloksen alustava otsikko on ristiriidassa lopullisten HVP:iden hakemiston kanssa; varmennettava ennen käyttöä. Äidinkielen kirjoitustaidon kriteerit ovat erillisissä määräyksissä; HVP ei sisällä yhtä oikeaa sisältöratkaisua. Kuvataiteen lukiodiplomilähteet ovat OPH:n sivuilla.

## Laadunvarmistus
Poimi aineprofiili ja muodosta yhteinen ohje. Liitä oikeat lähteet. Aja 10 testiä per tutor, korjaa ja aja uudelleen. Älä julkaise opiskelijoille ennen opettajan hyväksyntää ja organisaation käyttöoikeuksien selvitystä. Testitulokset eivät ole opiskelijadataa; älä kerää henkilöprofiileja. Python-työkalut ovat luonnoksia; alkuperäisaineistolla tehtävä ajotesti ja muunnosten auditointi ovat kesken.
