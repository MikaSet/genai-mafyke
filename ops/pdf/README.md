# Valtakunnalliset OPS- ja tutkinnon perusteet (PDF)

Tavoite: voimassa olevat suomenkieliset perusteasiakirjat: nuorten lukio, perusopetus ja kaikki 42 ammatillista perustutkintoa. YTO-opintojen vuoksi perustutkinnot ovat ensisijainen rajaus. Ammatti- ja erikoisammattitutkintojen lataaminen on valinnainen laajennus. Siirtymäajalla olevat perusteet voi ottaa mukaan erikseen.

**Tila 4.12.2026:** PDF-tiedostoja ei ole vielä varmennettu eikä tallennettu. Tämän keskustelun verkkoyhteys ei saanut ePerusteiden PDF-rajapintaa auki. Alla oleva lataaja on toteutettu OPH:n julkisen hakurajapinnan ja DokumenttiControllerin lähdekoodin perusteella; oikealla rajapinnalla toimivuutta ei ole testattu.

## Lataaminen
Aja tässä kansiossa `python lataa_ops.py` Python 3:lla. Mukaan myös ammatti- ja erikoisammattitutkinnot: `python lataa_ops.py --all-vocational`. Siirtymäajalla olevat ammatilliset perusteet: `--transition`. Lataaja tallentaa alkuperäiset PDF:t ja latausraportin, jossa on peruste- ja PDF-tunniste, diaarinumero, voimassaolo ja SHA-256. Tarkista raportin virheet ja asiakirjojen oikea versio ennen agenttiin lisäämistä. Älä tulkitse 42 PDF:ää yhdeksi agentin lähteeksi, vaan valitse tarpeelliset tiedostot.

## Viralliset lähteet
- [Ammatilliset perustutkinnot (42)](https://www.oph.fi/fi/koulutus-ja-tutkinnot/ammatilliset-perustutkinnot)
- [Ammatillisten perustutkintojen YTO](https://www.oph.fi/fi/koulutus-ja-tutkinnot/ammatillisten-perustutkintojen-yhteiset-tutkinnon-osat)
- [Lukion perusteet](https://www.oph.fi/fi/koulutus-ja-tutkinnot/lukion-opetussuunnitelmien-perusteet)
- [Perusopetuksen perusteet](https://www.oph.fi/fi/koulutus-ja-tutkinnot/perusopetuksen-opetussuunnitelman-perusteet)
- [ePerusteiden rajapinta](https://wiki.eduuni.fi/pages/viewpage.action?pageId=313140701)
- [OPH:n PDF-rajapinnan lähdekoodi](https://github.com/Opetushallitus/eperusteet/blob/dc6ef2c83f65de6c49970922a26d7da255448e0c/eperusteet/eperusteet-service/src/main/java/fi/vm/sade/eperusteet/resource/DokumenttiController.java)
