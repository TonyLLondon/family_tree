/**
 * Reader's name for a scan or file. Family scans are filed under codes such as
 * `AZtoFZ031236-01` (Antonio to Fulvia, 3 December 1936, page 1); archive images
 * under film and page numbers. No file code should reach a page as text.
 */

/** Letter codes: who wrote to whom. Followed by a DDMMYY date and a page number. */
const LETTERS = {
  AZtoFZ: "Antonio to Fulvia",
  AZtoFL: "Antonio to Fulvia",
  AZFL: "Antonio to Fulvia",
  FLtoAZ: "Fulvia to Antonio",
  FLAZ: "Fulvia to Antonio and Ester",
  CEFL: "Carlo Enrico Rivolta to Fulvia",
  FLCE: "Fulvia to Carlo Enrico Rivolta",
  DJFL: "David to Fulvia",
  Val: "Fulvia to Valerie",
  OML: "Michele Lewis to David and Fulvia",
  "M&GZ": "Mario Zerauschek and his wife to David and Fulvia",
  Mario: "Telegram from Mario Zerauschek",
  BertoZ: "Berto Zerauschek to Fulvia",
  LilyZ: "Lily Zerauschek to Fulvia",
  "L Zerauschek": "Lily Zerauschek to Fulvia",
  Tina: "Tina De Franceschi to Fulvia",
  Verona: "Vincenzo De Franceschi to Fulvia",
  "FL-Verona": "Fulvia to Vincenzo De Franceschi",
  "H Broadhead": "Herold, Gie & Broadhead, lawyers, to Tina De Franceschi",
  EnricaZer: "Enrica Zerauschek",
  BrunoZer: "Bruno Zerauschek to Fulvia",
  GuiliettaZer: "Giulietta Zerauschek",
};

/**
 * Codes that are wrong or say too little; each was read from the picture itself.
 * Keys are file names without the extension, or with `-*` for numbered pages;
 * a full name wins where two files share one.
 * @type {Record<string, { text: string, date?: string }>}
 */
const READ = {
  NAddobbati01: { text: "Zia Noemi Addobbati, 30 June 1918" },
  EAddobbati01: { text: "Zia Elsa Addobbati, Zara, 20 September 1919" },
  VAddobbati01: { text: "Zia Vittoria Addobbati with a group, about 1918–1920" },
  PAddoFam: { text: "The Addobbati family, about 1916–1920" },
  PAddobbati02: { text: "Dr Pietro and Simeone Addobbati" },
  PAddobbati02A: { text: "Dr Pietro and Simeone Addobbati, first photograph" },
  PAddobbati02B: { text: "Dr Pietro and Simeone Addobbati, second photograph" },
  "ZieAddobbati-*": { text: "The Addobbati aunts" },
  CBoara: { text: "Zio Casimiro Boara" },
  CasaBoara01: { text: "The Boara house, Piazza dell'Erbe, Zara" },
  SBoara: { text: "S. Boara, framed miniature" },
  VCarobbi: { text: "V. Carobbi, framed miniature" },
  IAddobbati140417: { text: "I. Addobbati, 14 April 1917" },
  "Nonno-Antonio1916": { text: "Nonno Antonio, 1916" },
  AZtoFZ070139: { text: "Antonio to Fulvia, 5 January 1939", date: "1939-01-05" },
  "AZtoFZ101141-*": { text: "Postcard from Antonio to Fulvia, 10 November 1941", date: "1941-11-10" },
  AZtoFZ160753: { text: "Telegram from Antonio to Fulvia, 16 July 1953", date: "1953-07-16" },
  "AZtoFL-ND-008-*": { text: "Antonio to Fulvia about the will, undated" },
  EZFLreVal: { text: "Antonio to Fulvia about Valerie, undated" },
  "EZFLreVal-ND": { text: "Antonio to Fulvia about Valerie, undated" },
  "AZtoFZ-LettersBox": { text: "The box that held the letters" },
  // Filed as Lily's; signed by Tina and dated 28 May.
  "LilyZ180565-*": { text: "Tina De Franceschi to Fulvia, 28 May 1965", date: "1965-05-28" },
  "HPW Sirmione-011": { text: "Postcard of Sirmione, Fulvia and friends to David, 26 March 1947", date: "1947-03-26" },
  "HPW Sirmione-011A": { text: "Postcard of Sirmione, Fulvia and friends to David, 26 March 1947, back", date: "1947-03-26" },
  "HPW Sirmione-012": { text: "Postcard of Sirmione, Mariarosa to Fulvia, 31 July 1967", date: "1967-07-31" },
  "HPW Sirmione-012A": { text: "Postcard of Sirmione, Mariarosa to Fulvia, 31 July 1967, back", date: "1967-07-31" },
  "HPW Sirmione-106": { text: "Postcard of Villa Donnagemma, David to his brother Keith, 20 July 1946", date: "1946-07-20" },
  "HPW Sirmione-106A": { text: "Postcard of Villa Donnagemma, David to his brother Keith, 20 July 1946, back", date: "1946-07-20" },
  "HPW Sirmione-116": { text: "Four friends at Villa Ester, Sirmione, 1946" },
  "HPW Sirmione-116A": { text: "Four friends at Villa Ester, Sirmione, 1946, back" },
  "HPW Sirmione-120": { text: "Postcard of Sirmione, David to Fulvia, 16 July 1946", date: "1946-07-16" },
  "HPW Sirmione-120A": { text: "Postcard of Sirmione, David to Fulvia, 16 July 1946, back", date: "1946-07-16" },
  "HPW Sirmione-121": { text: "Villa Pederiva, Montebelluna, August 1946" },
  "HPW Sirmione-121A": { text: "Villa Pederiva, Montebelluna, August 1946, back" },
  "HPW Sirmione-123": { text: "Fulvia at Sirmione, September 1946" },
  "HPW Sirmione-123A": { text: "Fulvia at Sirmione, September 1946, back" },
  "HPW Sirmione-142": { text: "Postcard of Sirmione, Fulvia to David, 24 March 1947", date: "1947-03-24" },
  "HPW Sirmione-142A": { text: "Postcard of Sirmione, Fulvia to David, 24 March 1947, back", date: "1947-03-24" },
  "HPW Sirmione-205": { text: "Fulvia with a newborn" },
  "HPW Sirmione-205A": { text: "Fulvia with a newborn, back" },
  "HPW Sirmione-179": { text: "Fulvia on the grass in England, about 1949" },
  "HPW Sirmione-180": { text: "Fulvia on the grass in England, about 1949, back" },
  "FLtoAZ-007": { text: "Fiume, with Abbazia in the distance, by an unknown traveller, 27 December 1898", date: "1898-12-27" },
  "FLtoAZ-008": { text: "Cephalonia, with Zante in the foreground, by an unknown traveller, 29 December 1898", date: "1898-12-29" },
  "FLtoAZ-009": { text: "Austrian boats in the Gulf of Fiume, by an unknown traveller, 27 December 1898", date: "1898-12-27" },
  "LZerauschek74-01": { text: "High winds rip roofs in city, Cape Town newspaper, about 1974" },
  "LZerauschek74-02": { text: "Lily Zerauschek on her wrecked veranda, Cape Town newspaper, about 1974" },
  NTree01: { text: "Boara and Addobbati family tree" },
  NTree02: { text: "Zerauschek and Herenda family tree" },
  NTree03A: { text: "Addobbati family tree, draft" },
  NTree03B: { text: "The Addobbati line from 1495" },
  NTree04: { text: "Zerauschek family tree, second copy" },
  NTree05: { text: "Boara and Addobbati family tree, second copy" },
  NFtree0xx: { text: "David Lewis's parents and grandparents, sketch" },
  FTCushen: { text: "Lewis, Cushen, Zerauschek and Addobbati family tree" },
  "FT-ExtraA-*": { text: "Family tree on squared paper" },
  "FT-ExtraB-*": { text: "Second family tree on squared paper" },
  "NDeFranchi-01": { text: "Simeone Addobbati's career, notes in English, page 1" },
  "NDeFranchi-02": { text: "Simeone Addobbati's career, notes in English, page 2" },
  "NDeFranchi-03": { text: "Simeone Addobbati's career, notes in English, page 3" },
  "NDeFranchi-04": { text: "Vienna War Archive on Simeone Addobbati, 20 December 1968, page 1" },
  "NDeFranchi-05": { text: "Vienna War Archive on Simeone Addobbati, 20 December 1968, page 2" },
  "NDeFranchi-06": { text: "Vienna War Archive on Simeone Addobbati, 20 December 1968, page 3" },
  TreeStump: { text: "Stump coat of arms" },
  FamHist180996: { text: "Fulvia's family history, September 1996" },
  NonnaNotes110100: { text: "Fulvia's note on the Addobbati dates, January 2000" },
  "VC&SBphoto": { text: "Portraits of Vittoria Carobbi and Simeone Boara" },
  "Zerauschek (1)": { text: "Baptism, marriage and death records" },
  "ior-l-ps-5-451": { text: "India Office Records, IOR/L/PS/5/451" },
  "pages-detail": { text: "Page details" },

  // David John Lewis's papers.
  "BESL110461-01": { text: "M. D. Burns, British Empire Service League, to David, 11 April 1961", date: "1961-04-11" },
  "BESL150461-01": { text: "David to M. D. Burns, 15 April 1961", date: "1961-04-15" },
  "BESL150461-02": { text: "David's address to the British Empire Service League, Ndola, 9 April 1961, page 1, top", date: "1961-04-15" },
  "BESL150461-03": { text: "David's address to the British Empire Service League, Ndola, 9 April 1961, page 1, foot", date: "1961-04-15" },
  "BESL150461-04": { text: "David's address to the British Empire Service League, Ndola, 9 April 1961, page 2, top", date: "1961-04-15" },
  "BESL150461-05": { text: "David's address to the British Empire Service League, Ndola, 9 April 1961, page 2, foot", date: "1961-04-15" },
  "BESL150461-06": { text: "David's address to the British Empire Service League, Ndola, 9 April 1961, page 3, top", date: "1961-04-15" },
  "BESL150461-07": { text: "David's address to the British Empire Service League, Ndola, 9 April 1961, page 3, foot", date: "1961-04-15" },
  "BESL150461-08": { text: "David's address to the British Empire Service League, Ndola, 9 April 1961, page 4", date: "1961-04-15" },
  "DJOath060552-01": { text: "David's oath of allegiance, Northern Rhodesia, 6 May 1952", date: "1952-05-06" },
  "DJOath060552-02": { text: "David's oath as magistrate, Fort Jameson, 1952", date: "1952-05-06" },
  "NRMed090856-01": { text: "Northern Rhodesia medical card, cover, 9 August 1956", date: "1956-08-09" },
  "ZamID050865-01": { text: "Zambian registration card, front, 5 August 1965", date: "1965-08-05" },
  "ZamID050865-02": { text: "Zambian registration card, back, 5 August 1965", date: "1965-08-05" },
  "ZamPass180364-01": { text: "Pass to the Secretariat building, Lusaka, front, 18 March 1964", date: "1964-03-18" },
  "Zampass180364-02": { text: "Pass to the Secretariat building, Lusaka, back, 18 March 1964", date: "1964-03-18" },
  "NRhodColOffList1957-01": { text: "Colonial Office List 1957, cover", date: "1957" },
  "NRhodColOffList1957-02": { text: "Colonial Office List 1957, title page", date: "1957" },
  "NRhodColOffList1961-01": { text: "Colonial Office List 1961, cover", date: "1961" },
  "NRhodColOffList1961-02": { text: "Colonial Office List 1961, title page", date: "1961" },
  "NRhodColOffList1963-01": { text: "Colonial Office List 1963, cover", date: "1963" },
  "NRhodColOffList1963-02": { text: "Colonial Office List 1963, title page", date: "1963" },
  AndrewGardner050499: { text: "Obituary of Andrew Gardner, The Independent, 5 April 1999", date: "1999-04-05" },
  // Filed under 1953; the letter is dated 1959, when the Lewises were at Ndola.
  "CongoGov1953-01": { text: "Stephen Lockhart, Elisabethville, to Fulvia, 18 October 1959, page 1", date: "1959-10-18" },
  "CongoGov1953-02": { text: "Stephen Lockhart, Elisabethville, to Fulvia, 18 October 1959, page 2", date: "1959-10-18" },
  "FBC-01": { text: "Federal Broadcasting Corporation letterhead", date: "1960-07-23" },
  FBC110760: { text: "Andrew Gardner's radio report from Ndola, 11 July 1960, typed copy", date: "1960-07-11" },
  "FBC110760-*": { text: "Andrew Gardner's radio report from Ndola, 11 July 1960", date: "1960-07-11" },
  "FBC120760-*": { text: "Andrew Gardner's radio report from Ndola, 12 July 1960", date: "1960-07-12" },
  "DjL-FBC230760-I": { text: "Andrew Gardner to David, 23 July 1960, typed copy", date: "1960-07-23" },
  FBCDjL230760: { text: "Andrew Gardner to David, 23 July 1960", date: "1960-07-23" },
  "FBC270760-001": { text: "Andrew Gardner to David, 23 July 1960", date: "1960-07-23" },
  "FBC270760-002": { text: "Script sent with the letter: report of 11 July 1960, page 1", date: "1960-07-23" },
  "FBC270760-003": { text: "Script sent with the letter: report of 11 July 1960, page 2", date: "1960-07-23" },
  "FBC270760-004": { text: "Script sent with the letter: report of 12 July 1960, page 1", date: "1960-07-23" },
  "FBC270760-005": { text: "Script sent with the letter: report of 12 July 1960, page 2", date: "1960-07-23" },
  "GH220760-001": { text: "The Governor-General's office to the District Commissioner, Ndola, 22 July 1960", date: "1960-07-22" },
  "GH220760-002": { text: "The Governor-General's broadcast on the refugees, 16 July 1960, page 1", date: "1960-07-22" },
  "GH220760-003": { text: "The Governor-General's broadcast on the refugees, 16 July 1960, page 2", date: "1960-07-22" },
  "GH220760-004": { text: "Press statement: British thanks for help to Congo refugees, 20 August 1960", date: "1960-08-20" },
  "NRG190760-001": { text: "The Governor's statement at Ndola, 12 July 1960", date: "1960-07-12" },
  "NRP140760-001": { text: "Orders for the air evacuation from Ndola, 14 July 1960, typed", date: "1960-07-14" },
  "NRP140760-002": { text: "Orders for the air evacuation from Ndola, 13 July 1960, police message form", date: "1960-07-13" },
  "Secret120261-*": { text: "Secret log kept at Ndola, 12–13 February 1961", date: "1961-02-12" },
  "UMHK250760-001": { text: "Union Minière to the Provincial Commissioner, Ndola, 25 July 1960", date: "1960-07-25" },
  "UMHK250760-002": { text: "J. P. Murray's reply to Union Minière, 2 August 1960", date: "1960-08-02" },
  "USAConsulate250760-01": { text: "Envelope from the US Air Attaché, Pretoria, July 1960", date: "1960-07-25" },
  "USAConsulate250760-02": { text: "Lt Col Don G. Gaylor, US Air Attaché, to David, 25 July 1960", date: "1960-07-25" },
  "USAConsulate140960-01": { text: "Envelope from the American Consulate General, Salisbury, 15 September 1960", date: "1960-09-14" },
  "USAConsulate140960-02": { text: "Joseph Palmer, American Consul General, to David, 14 September 1960", date: "1960-09-14" },
  DjLCV311063: { text: "David's CV, October 1963", date: "1963-10-31" },
  "CV-Dj1968": { text: "David's CV, about 1968, typed copy", date: "1968" },
  "CV-Dj1968-*": { text: "David's CV, about 1968", date: "1968" },
  "CV-Dj-1970": { text: "David's CV, about 1970", date: "1970" },
  "DJ-CV1996": { text: "David's CV, 1996", date: "1996" },
  LegCouncil200559: { text: "Election notice signed by David, Ndola, 20 May 1959", date: "1959-05-20" },
  NNews060656: { text: "The ‘Alice’ cult from Chinsali, Northern News, 6 June 1956", date: "1956-06-06" },
  Promo011260: { text: "David's appointment as Deputy Provincial Commissioner, December 1960", date: "1960-12-01" },
  "Livingstone-58-001": { text: "Group at Livingstone, 1958", date: "1958" },
  "Livingstone-58-002": { text: "Group at Livingstone, 1958, second print", date: "1958" },
  "KKK190969-O": { text: "David to President Kaunda, 19 September 1969", date: "1969-09-19" },
  "KKK061069-I": { text: "President Kaunda's private secretary to David, 6 October 1969", date: "1969-10-06" },
  KKK061069: { text: "State House letterhead, 6 October 1969", date: "1969-10-06" },
  DirectorZTV1966: { text: "Tax form for David's fees as a director of Zambia Television, 1965–66", date: "1966-03-31" },
  "Army-Dj160843": { text: "David to his parents and Keith, 16 August 1943, typed copy", date: "1943-08-16" },
  "Army-Dj160843-*": { text: "David to his parents and Keith, 16 August 1943", date: "1943-08-16" },
  // Unsigned and addressed to Brooke: David's own copy of a letter he sent.
  OGBrooke080585: { text: "David to Brigadier Brooke, 8 May 1985", date: "1985-05-08" },
  OGBrooke230985: { text: "Brigadier Brooke to David, 23 September 1985, typed copy", date: "1985-09-23" },
  "OGBrooke230985-*": { text: "Brigadier Brooke to David, 23 September 1985", date: "1985-09-23" },
  "01-DefenceMedal1945": { text: "Defence Medal, encyclopedia page" },
  "02-ItalyStar1945": { text: "Italy Star, encyclopedia page" },
  "03-WarMedal1945": { text: "War Medal 1939–1945, encyclopedia page" },
  "04-AfricaStar1945": { text: "Africa Star, encyclopedia page" },
  "05-1939-1945Star": { text: "1939–1945 Star, encyclopedia page" },
  "DJL-Medals-001": { text: "David's five campaign medals" },
  "DJL-Medals-002": { text: "David's five campaign medals, second photograph" },
  "DJL-Medals-003": { text: "David's US Silver Star" },
  "DJL-Medals-004": { text: "David's US Silver Star, closer" },
  "DJL-Medals-005": { text: "Back of the Silver Star: ‘For gallantry in action’" },
  "DJL-Medals-006": { text: "Defence Medal, front" },
  "DJL-Medals-007": { text: "War Medal, front" },
  "DJL-Medals-008": { text: "Defence Medal, back" },
  "DJL-Medals-009": { text: "War Medal, back" },
  "DJL-Medals310110-01": { text: "Leather box kept with the medals" },
  "DJL-Medals310110-02": { text: "Metal case engraved H, kept with the medals" },
  "DJ-BattOrd041245": { text: "Battalion Orders, 1st Welch, Sirmione, 4 December 1945, typed copy", date: "1945-12-04" },
  "DJ-BattOrd041245-*": { text: "Battalion Orders, 1st Welch, Sirmione, 4 December 1945", date: "1945-12-04" },
  "greek-brigade-order-of-the-day-1944-04-23": { text: "Order of the day for disarming the 1st Greek Brigade, 23 April 1944", date: "1944-04-23" },
  "greek-brigade-davids-notes-1944-04-23": { text: "David's pencilled notes of the plan, 23 April 1944", date: "1944-04-23" },
  "greek-brigade-leaflet-1944-04": { text: "The Greek Brigade's leaflet to the British troops, April 1944", date: "1944-04" },
  "husky-battle-order-april-1945-p1": { text: "Battle order for a night attack near Argenta, April 1945, page 1", date: "1945-04" },
  "husky-battle-order-april-1945-p2": { text: "Battle order for a night attack near Argenta, April 1945, page 2", date: "1945-04" },
  "maxim-cairo-menu-1944-02-27-cover": { text: "Menu of Maxim, Cairo, 27 February 1944, cover", date: "1944-02-27" },
  "maxim-cairo-menu-1944-02-27": { text: "Menu of Maxim, Cairo, 27 February 1944", date: "1944-02-27" },
  "ambassadors-cabaret-menu-1944-03-08": { text: "Menu of the Ambassador's Cabaret, Cairo, 8 March 1944", date: "1944-03-08" },
  "hotel-colombia-genoa-bill-1946-10": { text: "Hotel bill, Genoa, October 1946", date: "1946-10-27" },
  "DJ-RAFRecn270243-01": { text: "RAF aircraft recognition instructor's certificate, February 1943", date: "1943-02-27" },
  "DJ-RAFRecn270243-02": { text: "Back of the certificate: a map of Haifa and Acre", date: "1943-02-27" },
  // Filed under 1945; the stamp reads November 1946.
  "DJ-Release031145": { text: "Officers' Release Book, stamped November 1946", date: "1946-11-03" },
  "DJL-SStar211109": { text: "Ivor's note on the Silver Star, November 2009", date: "2009-11-27" },
  "DjSDiary1987-005": { text: "David's diary on the landing near Avola, 1987", date: "1987" },
  GLEberle: { text: "Obituary of Maj. Gen. George L. Eberle, Washington Post, 17 June 1978", date: "1978-06-17" },
  "Husky1943-01": { text: "Web search for Operation Husky, the invasion of Sicily" },
  KBT041083: { text: "Britain in Bloom awards, Daily Telegraph and The Times, 4 October 1983", date: "1983-10-04" },
  "KBT-008": { text: "Angela Rumbold MP at the fast-food litter awards, House of Commons" },
  "KBT-037": { text: "Clean World conference, Berlin, November 1975", date: "1975-11" },
  "KBT-042": { text: "David with James Bowling and Gordon Oakes MP at the conference" },
  "KBT-043": { text: "David with Angela Rumbold and David Hobbs" },
  "KBT-044": { text: "Fulvia at the White Swan" },
  "KBT-048": { text: "Princess Anne at Nantwich, Beautiful Britain in Bloom" },
  "KBT-050": { text: "Girl Guides ‘Adopt and Cherish’, 26 January 1983", date: "1983-01-26" },
  "FLDavid-IV-049": { text: "Birthday thanks from the Queen, 4 August 1981", date: "1981-08-04" },
  "FLDavid-IV-050": { text: "Clarence House to David, 29 December 1981", date: "1981-12-29" },
  "FLDavid-IV-053": { text: "Clarence House to David, 4 November 1982", date: "1982-11-04" },
  "FLDavid-V-012": { text: "Peter Walker, Energy Secretary, to David, September 1984", date: "1984-09" },
  "FLDavid-V-020": { text: "William Fickling to David, 18 May 1981", date: "1981-05-18" },
  "NRSoc290301.jpg": { text: "Northern Rhodesia reunion lunch form, March 2001", date: "2001-03-29" },
  NRSoc290301: { text: "Ivor to Ian Nicholas, 29 March 2001", date: "2001-03-29" },
  NRSoc110401: { text: "Ian Nicholas to Ivor, 11 April 2001", date: "2001-04-11" },
  NRSoc170401: { text: "Ivor to Ian Nicholas, 17 April 2001", date: "2001-04-17" },
  "AberdareBoys-1935": { text: "Aberdare Boys' County School prize day, 1936", date: "1936" },
  "DJ-Ref201036": { text: "School-leaver's reference from Marchant Harries, solicitors, 20 October 1936", date: "1936-10-20" },
  "DJ-Uni270639": { text: "Professor Mowat, Bristol, to David, 27 June 1939", date: "1939-06-27" },
  BristolRef011247: { text: "Testimonial from Professor MacInnes, Bristol, 1 December 1947", date: "1947-12-01" },
  "DJPPort180747-01": { text: "David's passport of July 1947, cover", date: "1947-07-18" },
  "DJPPort180747-02": { text: "David's passport of July 1947, first page", date: "1947-07-18" },
  "DJPPort180747-03": { text: "David's passport of July 1947, description and photograph", date: "1947-07-18" },
  "DJPPort280558-01": { text: "David's passport of 28 May 1958, cover", date: "1958-05-28" },
  "DJPPort280558-02": { text: "David's passport of 28 May 1958, first page", date: "1958-05-28" },
  "Neg-It01-1961-017": { text: "Woman in a straw hat, 1961", date: "1961" },

  "besl-presentation-1961": { text: "British Empire Service League address, 1961" },
  cv: { text: "CVs" },
  "nr-press": { text: "Northern Rhodesia press" },
  "zambia-kaunda": { text: "Letters with President Kaunda" },
  "zambia-tv": { text: "Zambia Television" },
  "condolences-nr-society": { text: "Letters to the Northern Rhodesia Society" },
  "tallinn-stump": { text: "Stump family records, Tallinn" },
  "tree-lead-1908": { text: "Search for a 1908 marriage" },
  "farsi-pages": { text: "Persian pages" },
  "ndola-1959": { text: "Ndola, 1959" },
  "northern-rhodesia": { text: "Northern Rhodesia" },
  "david-john-lewis-war": { text: "David's war service" },
  "FLFTree Album59": { text: "Count's title and arms of the Boara family" },

  // Photographs named by hand.
  "libya-1949-building-senussi-flags-banners": { text: "Castellated building dressed with Senussi flags, 1949" },
  "libya-1949-ceremonial-dais-arabic-banner": { text: "The dais, with a banner to ‘the beloved Emir’, 1949" },
  "libya-1949-crowd-senussi-flags-welcome-arch": { text: "Crowd with Senussi flags at the welcome arch, 1949" },
  "libya-1949-david-fulvia-group-steps": { text: "David and Fulvia with Libyan dignitaries on the steps, 1949" },
  "libya-1949-david-lewis-arab-leaders-garden": { text: "David with Emir Idris in the garden, 1949" },
  "libya-1949-david-lewis-walking-libyan-officials": { text: "David walking with Emir Idris, 1949" },
  "libya-1949-dignitaries-dais-table-served": { text: "Dignitaries served at the high table, 1949" },
  "libya-1949-formal-reception-banquet": { text: "The reception banquet, 1949" },
  "libya-1949-fulvia-group-libyan-dignitaries": { text: "Fulvia with Libyan dignitaries, 1949" },
  "libya-1949-italian-colonial-building-locals": { text: "People outside the castellated building, 1949" },
  "libya-1949-mounted-horsemen-procession": { text: "Mounted horsemen in procession, 1949" },
  "libya-1949-officials-meeting-terrace": { text: "British and Libyan officials on the terrace, 1949" },
  "libya-1949-procession-emir-portrait-carried": { text: "The Emir's portrait carried in procession, 1949" },
  "british-officers-libyan-leaders-tripolitania-c1949": { text: "British officers with Libyan leaders, Tripolitania, about 1949" },
  "colonial-event-soldier-guard-tripolitania-c1949": { text: "Soldier on guard at a public event, Tripolitania, about 1949" },
  "david-lewis-civilian-suit-tripolitania-c1949": { text: "David in a civilian suit, Tripolitania, about 1949" },
  "desert-group-military-vehicles-tripolitania-c1949": { text: "Desert group with military vehicles, Tripolitania, about 1949" },
  "formal-event-uniforms-tripolitania-c1949": { text: "Men in uniform at a formal event, Tripolitania, about 1949" },
  "speech-arabic-script-tripolitania-c1949": { text: "David with Emir Idris, another view, about 1949" },
  "airport-tarmac-dignitaries": { text: "Dignitaries greeted at the airport" },
  "boma-office-livingstone-1956-58-verso": { text: "Boma Office, Livingstone, 1956–58: back of the photograph" },
  "colonial-administrative-building-livingstone": { text: "Boma Office, Livingstone, 1956–58" },
  "david-lewis-inspecting-boys-brigade-livingstone-1957": { text: "David inspecting the Boys' Brigade, Livingstone, 1957" },
  "boys-brigade-inspection-inscription-1957": { text: "Boys' Brigade inspection, 1957: inscription" },
  "colonial-event-thatch-shelter-union-jack": { text: "Ceremony under a thatched canopy, with the Union Jack" },
  "colonial-officers-bush-hats-c1955": { text: "Officers in bush hats, about 1955" },
  "dalhousie-visit-ndola-1960": { text: "Lord and Lady Dalhousie at Ndola, November 1960" },
  "dalhousie-visit-ndola-1960-alt": { text: "Lord and Lady Dalhousie at Ndola, November 1960, another view" },
  "group-photo-government-house-livingstone": { text: "Group at Government House, Livingstone" },
  "late-colonial-group-photo": { text: "David with colleagues, late colonial period" },
  "legco-opening-15-january-1963": { text: "Opening of the Legislative Council, 15 January 1963" },
  "ndola-1961-j-james-photographer": { text: "Ndola, 1961, photographed by J. James" },
  "rraf-aircraft-dignitaries-ndola": { text: "Royal Rhodesian Air Force aircraft and dignitaries, Ndola" },
  "war-memorial-cairn-tin-hat": { text: "War memorial with a tin hat, Livingstone, 1957" },
  "war-memorial-cairn-tin-hat-alt": { text: "War memorial with a tin hat, Livingstone, 1957, another view" },
  "war-memorial-moth-hall-livingstone-1957-verso": { text: "War memorial, Livingstone, 1957: back of the photograph" },
  "celebration-scene-c1964": { text: "A celebration in Zambia, about 1964" },
  "decimal-currency-board-newspaper-clipping": { text: "Newspaper clipping on Zambia's Decimal Currency Board" },
  "1st-welch-battalion-parade-inspection-italy-c1945": { text: "1st Welch on parade, Italy, about 1945: inspection" },
  "1st-welch-battalion-parade-march-italy-c1945": { text: "1st Welch marching through an Italian town, about 1945" },
  "1st-welch-battalion-parade-c1945-third": { text: "1st Welch on parade, Italy, about 1945, another view" },
  "david-lewis-wartime-note-to-tina": { text: "David's wartime note to ‘Tina’" },
  "officers-mess-wartime-c1944": { text: "Officers' mess, Italy, about 1944" },
  "officers-mess-closeup-1-c1944": { text: "Officers' mess, Italy, about 1944: first close-up" },
  "officers-mess-closeup-2-c1944": { text: "Officers' mess, Italy, about 1944: second close-up" },
  "officers-mess-closeup-3-c1944": { text: "Officers' mess, Italy, about 1944: third close-up" },
  "officers-mess-closeup-4-c1944": { text: "Officers' mess, Italy, about 1944: fourth close-up" },
  "porto-san-giorgio-postcard-front-c1944": { text: "Postcard of Porto San Giorgio, about 1944, front" },
  "porto-san-giorgio-postcard-back-c1944": { text: "Postcard of Porto San Giorgio, about 1944, back" },
  "royal-regiment-wales-luncheon-ticket-1994": { text: "Royal Regiment of Wales luncheon ticket, 1994" },
  "three-officers-italian-garden-c1944": { text: "Three officers in an Italian garden, about 1944" },
  "view-of-jof-libya-c1942": { text: "View of Jof, Libya, about 1942" },
  "welch-last-parade-1st-london-inscription-verso": { text: "‘Last Parade in the 1st London’: back of the photograph" },
  "brooke-letter-physical-p1": { text: "Brigadier Brooke to David, 9 May 1985, page 1", date: "1985-05-09" },
  "brooke-letter-physical-p2": { text: "Brigadier Brooke to David, 9 May 1985, page 2", date: "1985-05-09" },
  "david-lewis-battledress-portrait-c1940": { text: "David in battledress, about 1940" },
  "david-lewis-commissioning-portrait-aberdare-c1940": { text: "David's commissioning portrait, Aberdare, about 1940" },
  "david-lewis-commissioning-portrait-aberdare-c1940-verso": { text: "Commissioning portrait, about 1940: back" },
  "david-lewis-service-dress-armagh-1941": { text: "David in service dress, Armagh, February 1941" },
  "david-lewis-service-dress-armagh-1941-verso": { text: "Service dress portrait, February 1941: back" },
  "envelope-major-lewis-florence-1951": { text: "Envelope to Major Lewis, Florence, October 1951", date: "1951-10" },
  "postcard-to-lieut-lewis-mef-july-1942-a": { text: "Postcard to David from his parents and Keith, 19 July 1942", date: "1942-07-19" },
  "postcard-to-lieut-lewis-mef-july-1942-b": { text: "Second postcard to David from home, 19 July 1942", date: "1942-07-19" },
  "postcard-to-lieut-lewis-mef-july-1942-c": { text: "Third postcard to David from home, 19 July 1942", date: "1942-07-19" },
  "cormick-saginian-elderly-woman-unidentified": { text: "Elderly woman, not identified" },
  "cormick-saginian-family-group-c1867": { text: "William and Tamar Cormick and family, about 1867" },
  "tamar-saginian-portrait-colourised-cdv-h-dixon": { text: "Tamar Saginian, coloured carte-de-visite by H. Dixon" },
  "william-cormick-firman-front": { text: "Royal decree issued to Dr William Cormick, front" },
  "william-cormick-portrait-fez-decorations": { text: "Dr William Cormick in a fez, with his decoration" },
  "william-cormick-portrait-uniform-cdv-h-dixon": { text: "Dr William Cormick in uniform, carte-de-visite by H. Dixon" },
  "william-cormick-tamar-saginian-two-couples-group": { text: "William Cormick and Tamar Saginian with two others" },
  "1868-marc-stump-olga-erbe-marriage-tallinn": { text: "Marriage of Marc Stump and Olga Erbe, Tallinn, 1868" },
  "1868-marc-stump-olga-erbe-family-register-tallinn": { text: "Marc Stump and Olga Erbe, family register, Tallinn, 1868" },
  "1868-marc-stump-olga-erbe-register-2-tallinn": { text: "Marc Stump and Olga Erbe, second register page, Tallinn, 1868" },
  "1869-jean-jaque-stump-baptism-tallinn": { text: "Baptism of Jean Jaque Stump, Tallinn, 1869" },
  "1871-arthur-roger-stump-baptism-tallinn": { text: "Baptism of Arthur Roger Stump, Tallinn, 1871" },
  "1872-marguerite-emilie-stump-baptism-tallinn": { text: "Baptism of Marguerite Emilie Stump, Tallinn, 1872" },
  "1874-antoinette-stump-baptism-tallinn": { text: "Baptism of Antoinette Stump, Tallinn, 1874" },
  "1874-jean-jaque-stump-burial-tallinn": { text: "Burial of Jean Jaque Stump, Tallinn, 1874" },
  "1880-etienne-stump-baptism-tallinn": { text: "Baptism of Etienne Stump, Tallinn, 1880" },
  "angela-maria-bottin-baptism-1824-reg315-316": { text: "Baptism of Angela Maria Bottin, 1824" },
  "perez-escobar-laurencia-1912-index-libro1-insc532": { text: "Laurencia Pérez Escobar in the Parral birth index, 1912" },
  "perez-escobar-laurencia-1912-index-libro1-insc532-crop": { text: "Laurencia Pérez Escobar in the Parral birth index, 1912: her line" },
  "2020-10-01 Sartip David Sakinian": { text: "Sartip Daoud Khan Saginian, scan of 1 October 2020" },
  "2020-10-01 Sartip David Sakinian 2": { text: "Sartip Daoud Khan Saginian, second scan of 1 October 2020" },
  "Burgess Anna and Fanny plate NYPL collection scan": { text: "Anna and Fanny Burgess, plate from the New York Public Library" },
  "Burgess Persian Letters hardcover binding photos scan 2020-09-26": { text: "The Burgess Persian Letters, photographs of the binding" },
  "Burgess Persian Letters related book pages Farsi scan 2020-10-02": { text: "Persian book pages kept with the letters, part 1" },
  "Burgess Persian Letters related book pages Farsi scan 2020-10-02 part 2": { text: "Persian book pages kept with the letters, part 2" },
  "NYPL Bulletin - Charles Burgess portrait plate painted in Persia": { text: "Charles Burgess, portrait painted in Persia" },
  "charles-burgess-pistol-drawing-1836": { text: "Charles Burgess's drawing of a pistol, 1836" },
  "charles-burgess-portrait": { text: "Charles Burgess" },
  "map-of-persia-east": { text: "Map of Persia, east" },
  "map-of-persia-west": { text: "Map of Persia, west" },
  "Merged Sections": { text: "The letters as published in the library's Bulletin" },
  "NYPL Bulletin Burgess Persian Letters Schwartz - 01 Charles portrait and article opening": { text: "1. Charles's portrait and the opening of the article" },
  "NYPL Bulletin Burgess Persian Letters Schwartz - 02 Part II Henry to Charles 1830": { text: "2. Henry to Charles, 1830" },
  "NYPL Bulletin Burgess Persian Letters Schwartz - 03 Part III Edward to parents Tabriz 1833": { text: "3. Edward to his parents, Tabriz, 1833" },
  "NYPL Bulletin Burgess Persian Letters Schwartz - 04 Part IV Edward to George commercial treaty 1841": { text: "4. Edward to George on the commercial treaty, 1841" },
  "NYPL Bulletin Burgess Persian Letters Schwartz - 05 Part V Edward to mother 1844": { text: "5. Edward to his mother, 1844" },
  "NYPL Bulletin Burgess Persian Letters Schwartz - 06 Part VI Edward to George 1845": { text: "6. Edward to George, 1845" },
  "NYPL Bulletin Burgess Persian Letters Schwartz - 07 Part VII cholera 1846": { text: "7. The cholera, 1846" },
  "NYPL Bulletin Burgess Persian Letters Schwartz - 08 Part VIII conclusion Gulhek 1849": { text: "8. Conclusion, Gulhek, 1849" },
  "NYPL Bulletin Burgess Persian Letters Schwartz - 09 Appendix Anna Burgess interview Daoud Khan": { text: "9. Appendix: Anna Burgess's interview with Daoud Khan" },
  "gazzetta-ufficiale-1931-01-30-bellini-zerauschek-page": { text: "Gazzetta Ufficiale, 30 January 1931, the Bellini surname: the page" },
  "gazzetta-ufficiale-1931-01-30-bellini-zerauschek": { text: "Gazzetta Ufficiale, 30 January 1931, the Bellini surname" },
  "gazzetta-ufficiale-1932-12-14-peristeridis-page": { text: "Gazzetta Ufficiale, 14 December 1932, Peristeridis: the page" },
  "gazzetta-ufficiale-1932-12-14-peristeridis": { text: "Gazzetta Ufficiale, 14 December 1932, Peristeridis" },
  "gazzetta-ufficiale-1933-10-31-manifattura-zaratina-page": { text: "Gazzetta Ufficiale, 31 October 1933, Manifattura Zaratina: the page" },
  "gazzetta-ufficiale-1933-10-31-manifattura-zaratina": { text: "Gazzetta Ufficiale, 31 October 1933, Manifattura Zaratina" },
  "gazzetta-ufficiale-1938-04-07-page-zerauschek": { text: "Gazzetta Ufficiale, 7 April 1938: the Zerauschek page" },
  "gazzetta-ufficiale-1938-04-07": { text: "Gazzetta Ufficiale, 7 April 1938" },
  "quaderni-crs-rovigno-24-zerauschek-passage": { text: "Quaderni of the Rovigno research centre, no. 24: Zerauschek passage" },
  "quaderni-crs-rovigno-24": { text: "Quaderni of the Rovigno research centre, no. 24" },
  "piccolo-1914-01-01-zerauschek-luxardo-page": { text: "Il Piccolo, 1 January 1914: Zerauschek and Luxardo page" },
  "piccolo-1914-01-01": { text: "Il Piccolo, 1 January 1914" },
  "piccolo-1923-09-12-addobbati-page": { text: "Il Piccolo, 12 September 1923: page with the Addobbati notice" },
  "piccolo-1923-09-12-addobbati": { text: "Il Piccolo, 12 September 1923: Addobbati notice" },
  "piccolo-1923-09-12-francesco-addobbati-death": { text: "Il Piccolo, 12 September 1923: death of Francesco Addobbati" },
  "piccolo-1923-09-12-francesco-addobbati-excerpt": { text: "Il Piccolo, 12 September 1923: Francesco Addobbati, excerpt" },
  "piccolo-1923-09-12-page-6-facsimile": { text: "Il Piccolo, 12 September 1923: page 6" },
  "piccolo-1923-10-26-lampo-sale-notice": { text: "Il Piccolo, 26 October 1923: sale of the motor sailer Lampo" },
  "piccolo-1923-10-26-page-6": { text: "Il Piccolo, 26 October 1923: page 6" },
  "piccolo-1923-10-26": { text: "Il Piccolo, 26 October 1923" },
  "piccolo-1923-10-27-page-6": { text: "Il Piccolo, 27 October 1923: page 6" },
  "piccolo-1923-10-27": { text: "Il Piccolo, 27 October 1923" },
  "piccolo-1923-10-28-page-8": { text: "Il Piccolo, 28 October 1923: page 8" },
  "piccolo-1923-10-28": { text: "Il Piccolo, 28 October 1923" },
  "piccolo-1962-12-30-addobbati-page": { text: "Il Piccolo, 30 December 1962: page with the Addobbati notice" },
  "piccolo-1962-12-30-addobbati": { text: "Il Piccolo, 30 December 1962: Addobbati notice" },
  "piccolo-1962-12-30-stefano-addobbati-excerpt": { text: "Il Piccolo, 30 December 1962: Stefano Addobbati, excerpt" },
  "piccolo-1962-12-30-stefano-addobbati-retirement": { text: "Il Piccolo, 30 December 1962: retirement of Stefano Addobbati" },
  "piccolo-1973-03-03-antonio-zerauschek-obituary": { text: "Il Piccolo, 3 March 1973: obituary of Antonio Zerauschek" },
  "piccolo-1973-03-03-page-13": { text: "Il Piccolo, 3 March 1973: page 13" },
  "piccolo-1973-03-03": { text: "Il Piccolo, 3 March 1973" },
  "piccolo-1978-02-14-riccardo-zerauschek-obituary": { text: "Il Piccolo, 14 February 1978: obituary of Riccardo Zerauschek" },
  "piccolo-1978-02-14": { text: "Il Piccolo, 14 February 1978" },
  "Marriage Addobbati Boara Zara 1890": { text: "Addobbati–Boara marriage, Zara, 1890" },
  "Marriage Addobbati Rovaro Brizzi Zara 1845": { text: "Addobbati–Rovaro Brizzi marriage, Zara, 1845" },
  "Marriage Boara Carobbi Zara 1849": { text: "Boara–Carobbi marriage, Zara, 1849" },
  "Marriage Boara Robustella Zara 1763": { text: "Boara–Robustella marriage, Zara, 1763" },
  "Marriage Castellanich Paletta Zara 1796": { text: "Castellanich–Paletta marriage, Zara, 1796" },
  "Marriage Daniele Addobbati Lanfranchi Zara 1730": { text: "Daniele Addobbati–Lanfranchi marriage, Zara, 1730" },
  "Marriage Daniele Addobbati Tori Zara 1749": { text: "Daniele Addobbati–Tori marriage, Zara, 1749" },
  "Marriage Kirchmayer Boara Zara 1869": { text: "Kirchmayer–Boara marriage, Zara, 1869" },
  "Marriage Lanfranchi Doriceo Zara 1707": { text: "Lanfranchi–Doriceo marriage, Zara, 1707" },
  "Marriage Lorenzo Addobbati Campi Zara 1752": { text: "Lorenzo Addobbati–Campi marriage, Zara, 1752" },
  "Marriage Luigi Addobbati Plarinò Zara 1766": { text: "Luigi Addobbati–Plarinò marriage, Zara, 1766" },
  "Marriage Paletta Pettessich Zara 1776": { text: "Paletta–Pettessich marriage, Zara, 1776" },
  "Marriage Plarinò Canova Zara 1732": { text: "Plarinò–Canova marriage, Zara, 1732" },
  "Marriage Rovaro Brizzi Castellanich Zara 1821": { text: "Rovaro Brizzi–Castellanich marriage, Zara, 1821" },
  "Marriage Velzek Boara Zara 1886": { text: "Velzek–Boara marriage, Zara, 1886" },
  "Marriage Zerauschek Guerino Zara 1850": { text: "Zerauschek–Guerino marriage, Zara, 1850" },
  "Marriage Zerauschek Herenda Pago 1878": { text: "Zerauschek–Herenda marriage, Pago, 1878" },
  "Matrimonio Addobbati Coltelli Zara 1811": { text: "Addobbati–Coltelli marriage, Zara, 1811" },
  "Matrimonio Addobbati Rota Zara 1775": { text: "Addobbati–Rota marriage, Zara, 1775" },
  "Birth Giobanni Addobbati Zara 1731": { text: "Birth of Giovanni Addobbati, Zara, 1731" },
  "Birth Luigi Addobbati Zara 1744 - entry crop": { text: "Birth of Luigi Addobbati, Zara, 1744: the entry" },
};

/** The seven pictures of Riccardo's refugee file, named only `image copy N`. */
const REFUGEE_FILE = {
  image: "Filing card, front",
  "image copy": "Filing card, back",
  "image copy 2": "Application for assistance, front",
  "image copy 3": "Application for assistance, back",
  "image copy 4": "Interview report, page 1",
  "image copy 5": "Interview report, page 2",
  "image copy 6": "File cover with registration stamp",
};

const BUNDLE_FILES = {
  "source.yaml": "Source details",
  "extracted.pdf.md": "Extracted text",
  "extracted.web.md": "Extracted text",
  "extracted.txt": "Extracted text",
  "mirror.html": "Saved copy of the web page",
  "original.pdf": "Original PDF",
  "CREDITS.md": "Picture credits",
  "README.md": "Notes",
};

/** Names that lose their capitals in all-lower-case file names. */
const NAMES = new Set(
  `addobbati anna antoinette antonio arab arabic armagh arthur atabak ausonia baudoin baudouin bellini boara bottin burgess
   carobbi cerpa charles chanco cormick daoud david dixon edward emilie erbe ester etienne eshtomp evans florence fulvia
   gazzetta gilli giuliano giuseppa guerino herenda idris islington italian italy jacques jean jaque jeanne lewis
   libya libyan livingstone luxardo mahmoudieh marc marguerite maria moorish mustowfi ndola obolensky olga pag parral
   perez persia peristeridis roger saginian senussi simeone sirmione stemp stump tabriz tallinn tamar tehran trieste
   tripolitania ulrich vera welch william zadar zara zerauschek zambia`.split(/\s+/),
);

/** @param {string} text */
const properNames = (text) =>
  text.replace(/\p{L}+/gu, (w) => (NAMES.has(w) ? w.charAt(0).toUpperCase() + w.slice(1) : w));

const MONTHS =
  "January February March April May June July August September October November December".split(" ");

/** @param {string | undefined} n */
const page = (n) => (n ? `, page ${Number(n)}` : "");

/**
 * What a coded name means; undefined when the name is not a known code.
 * `date` (ISO) puts dated scans in order.
 * @param {string} rel repo path, or a bare file name
 * @returns {{ text: string, date?: string } | undefined}
 */
export function scanCaption(rel) {
  const name = rel.split("/").pop() ?? rel;
  // Some medal pictures are filed twice, the second time with a number in front.
  const stem = name.normalize("NFC").replace(/\.[A-Za-z]{2,5}$/, "").replace(/^\d{3} (?=DJL-)/, "");
  const numbered = stem.match(/^(.*?)-0*(\d+)$/);

  if (READ[name] ?? READ[stem]) return READ[name] ?? READ[stem];
  if (numbered && READ[`${numbered[1]}-*`]) {
    const known = READ[`${numbered[1]}-*`];
    return { ...known, text: known.text + page(numbered[2]) };
  }
  if (rel.includes("its-iro-riccardo") && stem in REFUGEE_FILE) {
    return { text: REFUGEE_FILE[/** @type {keyof typeof REFUGEE_FILE} */ (stem)] };
  }

  const letter = stem.match(/^(.+?)[ -]*(\d\d)(\d\d)(\d\d)(?:-01(?=-))?(?:-0*(\d+))?$/);
  if (letter && letter[1] in LETTERS) {
    const [, who, day, month, year, n] = letter;
    const m = MONTHS[Number(month) - 1];
    if (m && Number(day) >= 1 && Number(day) <= 31) {
      return {
        text: `${LETTERS[/** @type {keyof typeof LETTERS} */ (who)]}, ${Number(day)} ${m} 19${year}${page(n)}`,
        date: `19${year}-${month}-${day}`,
      };
    }
  }

  let m;
  if ((m = stem.match(/^(Birth|Death) (.+) (\S+) (\d{4})$/))) {
    return { text: `${m[1]} of ${m[2]}, ${m[3]}, ${m[4]}` };
  }
  if ((m = stem.match(/^guida-trieste-(\d{4})-(full-text|.+-(?:page|excerpt))$/))) {
    const part = m[2] === "full-text" ? "whole text" : m[2].endsWith("-page") ? "Zerauschek page" : "Zerauschek excerpt";
    return { text: `Trieste directory, ${m[1]}: ${part}` };
  }
  if ((m = stem.match(/^FL-FTree Album(\d+)([AB])?(-T)?$/))) {
    return { text: `Album page ${Number(m[1])}${m[2] ? ` (${m[2]})` : ""}${m[3] ? ", typed text" : ""}` };
  }
  if ((m = stem.match(/^Album([78])0(\d\d)$/))) {
    return { text: `${m[1] === "7" ? "First" : "Second"} album, page ${Number(m[2])}` };
  }
  if ((m = stem.match(/^irdc-eshtomp-\w+-(\d{4})-(\d\d)-(\d\d)-p0*(\d+)/))) {
    return { text: `Newspaper of ${Number(m[3])}/${Number(m[2])}/${m[1]} (Persian calendar), page ${m[4]}` };
  }
  if ((m = stem.match(/^f0*(\d+)([rv])-folio/))) {
    return { text: `Folio ${m[1]}, ${m[2] === "r" ? "front" : "back"}` };
  }
  if ((m = stem.match(/^(?:page|printed)?[-_]?p?0*(\d+)$/i)) && !/^\d+$/.test(stem)) {
    return { text: `Page ${m[1]}` };
  }
  if ((m = stem.match(/^p0*(\d+)-([a-z][a-z-]*)$/))) {
    const part = { top: "top", bot: "bottom" }[m[2]] ?? properNames(m[2].replace(/-/g, " "));
    return { text: `Page ${m[1]}, ${part}` };
  }
  // Register films: only the image number means anything to a reader.
  if ((m = stem.match(/(?:-pos-0*(\d+)|(?:^|-)(?:f|film|frame-)?(\d{5}))$/))) {
    return { text: `Film image ${Number(m[1] ?? m[2])}` };
  }
  return undefined;
}

/**
 * A file or folder name as words: `libya-idris-1949` → `Libya idris 1949`.
 * @param {string} rel repo path, or a bare name
 */
export function fileCaption(rel) {
  const name = rel.split("/").pop() ?? rel;
  if (name in BUNDLE_FILES) return BUNDLE_FILES[/** @type {keyof typeof BUNDLE_FILES} */ (name)];
  const known = scanCaption(rel);
  if (known) return known.text;
  if (/^(pages?(-\w+)?|images?)$/i.test(name)) return "Page images";
  const plain = name
    .replace(/\.[A-Za-z0-9]{1,5}$/, "")
    .replace(/\b(1[5-9]\d\d|20\d\d)-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])\b/g, (_, y, m, d) => `${Number(d)} ${MONTHS[m - 1]} ${y}`)
    .replace(/\bc(1\d{3})\b/g, "c. $1")
    .replace(/[-_\s]+/g, " ")
    .trim();
  const words = name === name.toLowerCase() ? properNames(plain) : plain;
  return words.charAt(0).toUpperCase() + words.slice(1);
}

/** Link words that say only that a picture is there. */
const BARE_WORD = /^(here|link|file|scans?|image|picture|photo|photograph|cutting|clipping|facsimile|(page|register|index) image)$/i;
/** As bare, but they tell two pictures apart, so they stay when nothing better is known. */
const SHORT_WORD = /^(page|crop|first|second|portrait)$/i;

const NEWSPAPERS = [
  "Aberdare Leader", "Aberdeen Press", "Arbroath Herald", "Bury Free Press", "Buxton Advertiser", "Chelmsford Chronicle",
  "Cork Examiner", "Dublin Evening Packet", "Essex Newsman", "Irish Independent", "Leinster Express", "Limerick Chronicle",
  "Limerick Gazette", "Limerick Reporter", "London Evening Standard", "Lurgan Mail", "Merthyr Express",
  "Monmouthshire Merlin", "Morning Post", "Munster News", "Perthshire Advertiser", "Southern Reporter",
  "St Andrews Citizen", "Tipperary Free Press", "Waterford Citizen",
];

/**
 * Caption for a picture link. Link words that already name the picture are kept; a bare "scan" is
 * replaced by what the file is, or by nothing when its name does not say.
 * @param {string} rel repo path, or a bare file name
 * @param {string} words the link text
 * @returns {string}
 */
export function pictureCaption(rel, words) {
  const label = words.trim();
  const short = SHORT_WORD.test(label);
  if (!short && !BARE_WORD.test(label)) return label;
  const known = scanCaption(rel)?.text;
  if (known && !known.startsWith("Film image")) return known;
  const stem = (rel.split("/").pop() ?? rel).replace(/\.[A-Za-z]{2,5}$/, "").toLowerCase();
  const year = stem.match(/^(1[5-9]\d\d|20\d\d)-(.+)$/);
  if (year) {
    const paper = NEWSPAPERS.find((n) => year[2].startsWith(n.toLowerCase().replace(/ /g, "-")));
    if (paper) return `${paper}, ${year[1]}`;
    if (year[2].startsWith("census")) return `${year[1]} census`;
  }
  return short ? label : "";
}

/** Marks of a scan code: capitals run into words or numbers, date codes, bare counters. */
const CODE_CAPTION =
  /[a-z][A-Z]|_|\d{5}|\b[A-Z]{2,}\d|^\S*\d\S*$|\b[A-Z]{2,}[A-Za-z]*(?: [IVX]+)? 0*\d{2,3}$|\b0\d{1,3}$|\b[A-Z]{3,}[a-z]/;

/**
 * True when a file would be captioned with its scan code. It needs a line in READ.
 * @param {string} rel
 */
export const captionIsCode = (rel) => !(rel.split("/").pop() in BUNDLE_FILES) && !scanCaption(rel) && CODE_CAPTION.test(fileCaption(rel));

const FILE_NAME = /\.(jpe?g|png|gif|webp|tiff?|pdf|docx?|md|ya?ml|json|html|txt)$/i;

/**
 * True when link text is a file name, a path or a scan code, not words.
 * @param {string} text
 * @param {string} rel repo path of the link's target
 */
export function isFileText(text, rel) {
  const t = text.trim();
  if (FILE_NAME.test(t) || /^(\.{0,2}\/)*(media|sources|corpus|people|topics|stories|research)\/\S/.test(t)) return true;
  const stem = (rel.split("/").pop() ?? "").replace(/\.[A-Za-z]{2,5}$/, "");
  return t === stem && (/^[^\s]*[-_\d][^\s]*$/.test(t) || !!scanCaption(rel));
}

/** Scans of blank paper, and files only a program reads. */
export const NOT_FOR_READERS = /^[lp]blank\.jpg$|\.(json|xml|html|ya?ml|lcpdf)$/i;

/** Tree numbers, record database ids, repo paths and script names. */
const CODES = [
  /(?<![\w/.-])[IF]\d{2,3}(?![\w/-])/,
  /@[SIF]\d+@|\btreeId\b|family-tree\.json|also_known_as/,
  /\b(?:BMD|GBC|GBPRS|TNA\/RG\d+)\/[A-Z\d]+\/\S+|\bR_\d{6,}/,
  /`(?:media|sources|people|topics|stories|manual|scripts|research|web|archive)\/[^`]*`/,
  /`[^`\s]+\.(?:md|py|json|ya?ml|html)`/,
];

/**
 * The first code in a line of prose that means nothing to a reader; link
 * targets do not count.
 * @param {string} line markdown
 * @returns {string | undefined}
 */
export function codeInProse(line) {
  const prose = line.replace(/\]\((?:[^()]|\([^()]*\))*\)/g, "]").replace(/<?https?:\/\/\S+/g, "");
  for (const re of CODES) {
    const m = prose.match(re);
    if (m) return m[0];
  }
}
