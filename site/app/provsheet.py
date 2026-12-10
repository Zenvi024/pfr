"""Finals codal sheet: the provisions, parts of provisions and enumerations most likely to be tested, for
every topic, in one printable document (about 5 pages of long bond, two columns).

The text comes from data/codal.json, so it stays verbatim. SPEC lists, per topic, the articles to show.
An entry is either a codal key ("FC 2": the whole article) or (key, picks), where picks is a list of
paragraph indexes and/or replacement strings. A replacement string is the article's own text cut down;
"…" marks where words were left out. Source marks such as "(53a)" are dropped.
"""
import html, re
from enumtags import items as enum_items, pick as enum_pick, chip as enum_chip, tag_text as enum_text

SPEC = [
 ('laws', [
  ('NCC 2', ["Laws shall take effect after fifteen days following the completion of their publication either in the Official Gazette, or in a newspaper of general circulation in the Philippines, unless it is otherwise provided."]),
  'NCC 3', 'NCC 4',
  ('NCC 6', ["Rights may be waived, unless the waiver is contrary to law, public order, public policy, morals, or good customs, or prejudicial to a third person with a right recognized by law."]),
  ('NCC 7', [0]), ('NCC 13', [2]), 'NCC 15', ('NCC 16', [0, "However, intestate and testamentary successions, both with respect to the order of succession and to the amount of successional rights and to the intrinsic validity of testamentary provisions, shall be regulated by the national law of the person whose succession is under consideration …"]), ('NCC 17', [0, 2]),
 ]),
 ('human', [
  'NCC 19', 'NCC 20', 'NCC 21', 'NCC 22', 'NCC 26',
  ('NCC 29', ["When the accused in a criminal prosecution is acquitted on the ground that his guilt has not been proved beyond reasonable doubt, a civil action for damages for the same act or omission may be instituted. Such action requires only a preponderance of evidence. …"]),
  ('NCC 33', ["In cases of defamation, fraud, and physical injuries, a civil action for damages, entirely separate and distinct from the criminal action, may be brought by the injured party. …"]),
  'ROC111 7',
 ]),
 ('persons', ['NCC 37', ('NCC 39', ["The following circumstances, among others, modify or limit capacity to act: age, insanity, imbecility, the state of being a deaf-mute, penalty, prodigality, family relations, alienage, absence, insolvency and trusteeship. …"]), 'NCC 40', 'NCC 41', 'NCC 42', ('NCC 43', ["If there is a doubt, as between two or more persons who are called to succeed each other, as to which of them died first, whoever alleges the death of one prior to the other, shall prove the same; in the absence of proof, it is presumed that they died at the same time …"])]),
 ('req', [
  ('FC 1', ["Marriage is a special contract of permanent union between a man and a woman entered into in accordance with law for the establishment of conjugal and family life. … whose nature, consequences, and incidents are governed by law and not subject to stipulation, except that marriage settlements may fix the property relations during the marriage within the limits provided by this Code."]),
  'FC 2', 'FC 3', 'FC 4', 'FC 5', 'FC 7',
  ('FC 8', ["The marriage shall be solemnized publicly in the chambers of the judge or in open court, in the church, chapel or temple, or in the office the consul-general … and not elsewhere, except in cases of marriages contracted on the point of death or in remote places …, or where both of the parties request the solemnizing officer in writing …"]),
  ('FC 14', ["In case either or both of the contracting parties, not having been emancipated by a previous marriage, are between the ages of eighteen and twenty-one, they shall … exhibit to the local civil registrar, the consent to their marriage of their father, mother, surviving parent or guardian, or persons having legal charge of them, in the order mentioned. …"]),
  ('FC 15', ["Any contracting party between the age of twenty-one and twenty-five shall be obliged to ask their parents or guardian for advice upon the intended marriage. If they do not obtain such advice, or if it be unfavorable, the marriage license shall not be issued till after three months following the completion of the publication of the application therefor. …"]),
  ('FC 20', ["The license shall be valid in any part of the Philippines for a period of one hundred twenty days from the date of issue, and shall be deemed automatically canceled at the expiration of the said period if the contracting parties have not made use of it. …"]),
  ('FC 21', [0]), 'FC 26', 'FC 27', ('FC 28', ["If the residence of either party is so located that there is no means of transportation to enable such party to appear personally before the local civil registrar, the marriage may be solemnized without necessity of a marriage license."]),
  ('FC 34', ["No license shall be necessary for the marriage of a man and a woman who have lived together as husband and wife for at least five years and without any legal impediment to marry each other. The contracting parties shall state the foregoing facts in an affidavit … The solemnizing officer shall also state under oath that he ascertained the qualifications … and found no legal impediment to the marriage."]),
 ]),
 ('void', ['FC 35', 'FC 36', 'FC 37', 'FC 38', 'FC 39', 'FC 40', ('FC 41', [0, "For the purpose of contracting the subsequent marriage … the spouse present must institute a summary proceeding … for the declaration of presumptive death of the absentee, without prejudice to the effect of reappearance of the absent spouse."]),
  ('FC 43', [0, "(1) The children of the subsequent marriage conceived prior to its termination shall be considered legitimate …;", "(2) The absolute community of property or the conjugal partnership … shall be dissolved and liquidated, but if either spouse contracted said marriage in bad faith, his or her share of the net profits … shall be forfeited in favor of the common children or, if there are none, the children of the guilty spouse by a previous marriage or in default of children, the innocent spouse;", "(3) Donations by reason of marriage shall remain valid, except that if the donee contracted the marriage in bad faith, such donations … are revoked by operation of law;", 4, "(5) The spouse who contracted the subsequent marriage in bad faith shall be disqualified to inherit from the innocent spouse by testate and intestate succession."]),
  'FC 44']),
 ('voidable', ['FC 45', 'FC 46',
  ('FC 47', [0, "(1) For causes mentioned in number 1 of Article 45 by the party whose parent or guardian did not give his or her consent, within five years after attaining the age of twenty-one, or by the parent or guardian … at any time before such party has reached the age of twenty-one;", "(2) For causes mentioned in number 2 of Article 45, by the same spouse, who had no knowledge of the other's insanity; or by any relative or guardian … of the insane, at any time before the death of either party, or by the insane spouse during a lucid interval or after regaining sanity;", 3, 4, 5]),
  ('FC 50', [0]), 'FC 53', 'FC 54']),
 ('ls', [
  ('FC 55', list(range(11))), 'FC 56', 'FC 57', 'FC 58',
  ('FC 63', [0, 1, 2, "(3) The custody of the minor children shall be awarded to the innocent spouse, subject to the provisions of Article 213 …", 4]),
  ('FC 64', ["After the finality of the decree of legal separation, the innocent spouse may revoke the donations made by him or by her in favor of the offending spouse, as well as the designation of the latter as beneficiary in any insurance policy, even if such designation be stipulated as irrevocable. … The action to revoke the donation under this Article must be brought within five years from the time the decree of legal separation has become final."]),
  ('FC 66', [0, 1, 2]),
 ]),
 ('rights', ['FC 68', ('FC 69', [0]), ('FC 70', ["The spouses are jointly responsible for the support of the family. The expenses for such support and other conjugal obligations shall be paid from the community property and, in the absence thereof, from the income or fruits of their separate properties. …"]),
  ('FC 73', [0, "… In case of disagreement, the court shall decide whether or not: (1) The objection is proper, and (2) Benefit has accrued to the family prior to the objection or thereafter. …"])]),
 ('ms', ['FC 74', 'FC 75', ('FC 77', ["The marriage settlements and any modification thereof shall be in writing, signed by the parties and executed before the celebration of the marriage. They shall not prejudice third persons unless they are registered …"]), 'FC 82', 'FC 84', 'FC 86', 'FC 87']),
 ('acp', [
  'FC 88', 'FC 91', 'FC 92', 'FC 93',
  ('FC 94', [0, 1, 2, 3, "(4) All taxes, liens, charges and expenses … upon the community property;", "(5) All taxes and expenses for mere preservation … upon the separate property of either spouse used by the family;", "(6) Expenses to enable either spouse to commence or complete a professional or vocational course, or other activity for self-improvement;", 7, "(8) The value of what is donated or promised by both spouses in favor of their common legitimate children for the exclusive purpose of commencing or completing a professional or vocational course …;", "(9) Ante-nuptial debts of either spouse other than those falling under paragraph (7) of this Article, the support of illegitimate children of either spouse, and liabilities incurred by either spouse by reason of a crime or a quasi-delict, in case of absence or insufficiency of the exclusive property of the debtor-spouse, the payment of which shall be considered as advances to be deducted from the share of the debtor-spouse upon liquidation of the community; and", 10, 11]),
  ('FC 96', ["The administration and enjoyment of the community property shall belong to both spouses jointly. In case of disagreement, the husband's decision shall prevail, subject to recourse to the court by the wife for proper remedy, which must be availed of within five years from the date of the contract implementing such decision.", "In the event that one spouse is incapacitated or otherwise unable to participate in the administration …, the other spouse may assume sole powers of administration. These powers do not include disposition or encumbrance without authority of the court or the written consent of the other spouse. In the absence of such authority or consent, the disposition or encumbrance shall be void. However, the transaction shall be construed as a continuing offer … perfected … upon the acceptance by the other spouse or authorization by the court before the offer is withdrawn …."]),
  'FC 99',
  ('FC 100', [0, 1, 2, "(3) In the absence of sufficient community property, the separate property of both spouses shall be solidarily liable for the support of the family. …"]),
  ('FC 101', ["If a spouse without just cause abandons the other or fails to comply with his or her obligations to the family, the aggrieved spouse may petition the court for receivership, for judicial separation of property or for authority to be the sole administrator …", "… The spouse who has left the conjugal dwelling for a period of three months or has failed within the same period to give any information as to his or her whereabouts shall be prima facie presumed to have no intention of returning …"]),
  ('FC 102', [0, "(2) The debts and obligations of the absolute community shall be paid out of its assets. In case of insufficiency …, the spouses shall be solidarily liable for the unpaid balance with their separate properties …", "(4) The net remainder of the properties of the absolute community shall constitute its net assets, which shall be divided equally between husband and wife, unless a different proportion or division was agreed upon in the marriage settlements, or unless there has been a voluntary waiver of such share … For purpose of computing the net profits subject to forfeiture …, the said profits shall be the increase in value between the market value of the community property at the time of the celebration of the marriage and the market value at the time of its dissolution.", "(5) [Presumptive legitimes delivered per Art. 51.]", "(6) … the conjugal dwelling and the lot on which it is situated shall be adjudicated to the spouse with whom the majority of the common children choose to remain. Children below the age of seven years are deemed to have chosen the mother, unless the court has decided otherwise. …"]),
  ('FC 103', ["… If no judicial settlement proceeding is instituted, the surviving spouse shall liquidate the community property either judicially or extra-judicially within one year from the death of the deceased spouse. If upon the lapse of the said period, no liquidation is made, any disposition or encumbrance involving the community property of the terminated marriage shall be void.", 2]),
 ]),
 ('cpg', [
  ('FC 106', ["Under the regime of conjugal partnership of gains, the husband and wife place in a common fund the proceeds, products, fruits and income from their separate properties and those acquired by either or both spouses through their efforts or by chance, and, upon dissolution …, the net gains or benefits obtained by either or both spouses shall be divided equally between them, unless otherwise agreed in the marriage settlements."]),
  'FC 109', 'FC 116', ('FC 117', [0, 1, 2, 3, "(4) The share of either spouse in the hidden treasure …;", 5, 6, 7]),
  ('FC 118', ["Property bought on installments paid partly from exclusive funds of either or both spouses and partly from conjugal funds belongs to the buyer or buyers if full ownership was vested before the marriage and to the conjugal partnership if such ownership was vested during the marriage. …"]),
  ('FC 120', ["When the cost of the improvement made by the conjugal partnership and any resulting increase in value are more than the value of the property at the time of the improvement, the entire property of one of the spouses shall belong to the conjugal partnership, subject to reimbursement of the value of the property of the owner-spouse at the time of the improvement; otherwise, said property shall be retained in ownership by the owner-spouse, likewise subject to reimbursement of the cost of the improvement.", "In either case, the ownership … shall be vested upon the reimbursement, … made at the time of the liquidation …"]),
  ('FC 124', ["[Same as Art. 96: joint administration; the husband's decision prevails on disagreement, subject to the wife's recourse to court within five years; sole administration does not include disposition or encumbrance without court authority or the written consent of the other spouse; otherwise void, but a continuing offer.]"]),
  ('FC 129', [0, "(1) An inventory shall be prepared … (2) Amounts advanced by the conjugal partnership in payment of personal debts and obligations of either spouse shall be credited to the conjugal partnership as an asset thereof.", "(3) Each spouse shall be reimbursed for the use of his or her exclusive funds in the acquisition of property or for the value of his or her exclusive property, the ownership of which has been vested by law in the conjugal partnership.", "(4) The debts and obligations of the conjugal partnership shall be paid out of the conjugal assets. In case of insufficiency of said assets, the spouses shall be solidarily liable for the unpaid balance with their separate properties …", "(5) [Remaining exclusive properties delivered to each spouse.] (6) [Loss of either spouse's movables used for the family, even by fortuitous event: paid from conjugal funds.]", "(7) The net remainder of the conjugal partnership properties shall constitute the profits, which shall be divided equally between husband and wife, unless a different proportion or division was agreed upon in the marriage settlements or unless there has been a voluntary waiver or forfeiture of such share …", "(8) [Presumptive legitimes delivered per Art. 51.] (9) [Conjugal dwelling: same rule as Art. 102(6).]"]),
 ]),
 ('sep', ['FC 134', ('FC 135', [0, 1, 2, 3, "(4) That the spouse of the petitioner has abandoned the latter or failed to comply with his or her obligations to the family …;", 5, 6])]),
 ('unions', [
  ('FC 147', ["When a man and a woman who are capacitated to marry each other, live exclusively with each other as husband and wife without the benefit of marriage or under a void marriage, their wages and salaries shall be owned by them in equal shares and the property acquired by both of them through their work or industry shall be governed by the rules on co-ownership.", "In the absence of proof to the contrary, properties acquired while they lived together shall be presumed to have been obtained by their joint efforts, work or industry, and shall be owned by them in equal shares. … a party who did not participate in the acquisition … shall be deemed to have contributed jointly … if the former's efforts consisted in the care and maintenance of the family and of the household.", 2, "When only one of the parties to a void marriage is in good faith, the share of the party in bad faith in the co-ownership shall be forfeited in favor of their common children. … In the absence of descendants, such share shall belong to the innocent party. In all cases, the forfeiture shall take place upon termination of the cohabitation."]),
  ('FC 148', ["In cases of cohabitation not falling under the preceding Article, only the properties acquired by both of the parties through their actual joint contribution of money, property, or industry shall be owned by them in common in proportion to their respective contributions. In the absence of proof to the contrary, their contributions and corresponding shares are presumed to be equal. …", 1, 2]),
 ]),
 ('family', [('FC 149', ["The family, being the foundation of the nation, is a basic social institution which public policy cherishes and protects. …"]), 'FC 150', ('FC 151', ["No suit between members of the same family shall prosper unless it should appear from the verified complaint or petition that earnest efforts toward a compromise have been made, but that the same have failed. …", 1])]),
 ('famhome', ['FC 152', ('FC 153', ["The family home is deemed constituted on a house and lot from the time it is occupied as a family residence. …"]), 'FC 154', 'FC 155', ('FC 157', ["The actual value of the family home shall not exceed, at the time of its constitution, the amount of three hundred thousand pesos in urban areas, and two hundred thousand pesos in rural areas …"]), 'FC 158',
  ('FC 159', ["The family home shall continue despite the death of one or both spouses or of the unmarried head of the family for a period of ten years or for as long as there is a minor beneficiary, and the heirs cannot partition the same unless the court finds compelling reasons therefor. …"])]),
 ('patern', ['FC 163', ('FC 164', [0, "Children conceived as a result of artificial insemination of the wife with the sperm of the husband or that of a donor or both are likewise legitimate children of the husband and his wife, provided, that both of them authorized or ratified such insemination in a written instrument executed and signed by them before the birth of the child. …"]), 'FC 165', 'FC 166', 'FC 167', 'FC 168', 'FC 170', 'FC 171',
  ('FC 176', ["Illegitimate children shall use the surname and shall be under the parental authority of their mother, and shall be entitled to support in conformity with this Code. However, illegitimate children may use the surname of their father if their filiation has been expressly recognized by the father through the record of birth appearing in the civil register, or when an admission in a public document or private handwritten instrument is made by the father. … The legitime of each illegitimate child shall consist of one-half of the legitime of a legitimate child."])]),
 ('filiat', ['FC 172', 'FC 173', 'FC 175', 'FC 177', 'FC 178', 'FC 180']),
 ('adopt', [
  ('RA11642 21', [0, "(a) Any Filipino citizen at least twenty-five (25) years of age, who …; at least sixteen (16) years older than the adoptee; …: Provided, That the requirement of sixteen (16)-years difference … may be waived when the adopter is the biological parent of the adoptee, or is the spouse of the adoptee's parent;", 2, 3, "(e) Foreign nationals who are permanent or habitual residents of the Philippines for at least five (5) years possessing the same qualifications … [residency can be waived in three cases];", 9, 10, 11, 12]),
  ('RA11642 22', [0, 1, 2, 3, 4, 5, 6, "(g) A child whose biological or adoptive parents have died: Provided, That no proceedings shall be initiated within six (6) months from the time of death of said parents; or", 8]),
  ('RA11642 23', ["Whose Consent is Necessary to the Adoption. – … the written consent of the following to the adoption are hereby required:", 1, "(b) The biological parents of the child, if known, or the legal guardian, or the proper government instrumentality which has legal custody of the child, except in the case of a Filipino of legal age if, prior to the adoption, said person has been consistently considered and treated as their own child by the adopters for at least three (3) years;", 3, "(d) The illegitimate children, ten (10) years of age or over, of the adopter if living with said adopter or over whom the adopter exercises parental authority …; and", 5, "Provided, That children under ten (10) years of age shall be counseled and consulted, but shall not be required to execute … consent."]),
  ('RA11642 41', ["Legitimacy. – The adoptee shall be considered the legitimate child of the adopter for all intents and purposes … The legitimate filiation that is created between the adopter and adoptee shall be extended to the adopter's parents, adopter's legitimate siblings, and legitimate descendants."]),
  ('RA11642 47', ["Grounds for Rescission of Administrative Adoption. – The adoption may be rescinded only upon the petition of the adoptee … on any of the following grounds committed by the adopter(s):", 1, 2, 3, 4]),
 ]),
 ('support', ['FC 194', 'FC 195', 'FC 199', 'FC 201', 'FC 202']),
 ('pa', [
  'FC 211', 'FC 213', ('FC 214', ["In case of death, absence or unsuitability of the parents, substitute parental authority shall be exercised by the surviving grandparent. …"]), ('FC 216', [0, 1, 2, 3]), 'FC 218',
  ('FC 219', [0, 1]),
  ('FC 220', [0, "(1) To keep them in their company, to support, educate and instruct them by right precept and good example … (2) To give them love and affection, advice and counsel, companionship and understanding;", "(3) … moral and spiritual guidance … (4) … protect … their physical and mental health … (5) … supervise their activities, recreation and association with others …;", "(6) To represent them in all matters affecting their interests; (7) To demand from them respect and obedience; (8) To impose discipline on them as may be required under the circumstances; and (9) …"]),
  ('FC 225', ["The father and the mother shall jointly exercise legal guardianship over the property of the unemancipated common child without the necessity of a court appointment. In case of disagreement, the father's decision shall prevail, unless there is a judicial order to the contrary.", "Where the market value of the property or the annual income of the child exceeds P50,000, the parent concerned shall be required to furnish a bond … not less than ten per centum (10%) of the value of the property or annual income …"]),
  'FC 228', 'FC 229', 'FC 230',
  ('FC 231', [0, "(1) Treats the child with excessive harshness or cruelty; (2) Gives the child corrupting orders, counsel or example;", "(3) Compels the child to beg; or (4) Subjects the child or allows him to be subjected to acts of lasciviousness.", "… If the degree of seriousness so warrants, or the welfare of the child so demands, the court shall deprive the guilty party of parental authority or adopt such other measures as may be proper under the circumstances. …"]),
  'FC 232', 'FC 233',
 ]),
 ('eman', ['FC 234', ('FC 236', [0, 1])]),
 ('names', ['NCC 364', 'NCC 369', 'NCC 370', 'NCC 371', 'NCC 372', 'NCC 373', 'NCC 376']),
 ('absence', ['NCC 390', 'NCC 391']),
 ('funerals', ['NCC 305']),
 ('civreg', ['NCC 412', ('RA9048 1', ["Authority to Correct Clerical or Typographical Error and Change of First Name or Nickname. – No entry in a civil register shall be changed or corrected without a judicial order, except for clerical or typographical errors and change of first name or nickname, the day and month in the date of birth or sex of a person where it is patently clear that there was a clerical or typographical error or mistake in the entry …"])]),
]

# ★ the articles most likely to be asked outright; HL: the exact words inside an article to mark with the highlighter.
STARS = ['NCC 2', 'NCC 4', 'NCC 15', 'NCC 16', 'NCC 17', 'NCC 21', 'ROC111 7', 'NCC 41', 'NCC 43',
        'FC 2', 'FC 3', 'FC 4', 'FC 26', 'FC 34', 'FC 35', 'FC 36', 'FC 37', 'FC 38', 'FC 40', 'FC 41', 'FC 43',
        'FC 45', 'FC 46', 'FC 47', 'FC 53', 'FC 55', 'FC 56', 'FC 63', 'FC 75', 'FC 87', 'FC 92', 'FC 94', 'FC 96',
        'FC 109', 'FC 117', 'FC 147', 'FC 148', 'FC 155', 'FC 166', 'FC 170', 'FC 172', 'FC 176',
        'RA11642 21', 'RA11642 23', 'FC 195', 'FC 213', 'FC 216', 'FC 219', 'NCC 390', 'NCC 391']
STARS = set(STARS)
HL = {
 'NCC 2': ['fifteen days following the completion of their publication', 'unless it is otherwise provided'],
 'NCC 3': ['Ignorance of the law excuses no one'],
 'NCC 4': ['Laws shall have no retroactive effect, unless the contrary is provided'],
 'NCC 6': ['unless the waiver is contrary to law, public order, public policy, morals, or good customs, or prejudicial to a third person'],
 'NCC 15': ['are binding upon citizens of the Philippines, even though living abroad'],
 'NCC 16': ['law of the country where it is situated', 'national law of the person whose succession is under consideration'],
 'NCC 17': ['laws of the country in which they are executed', 'shall not be rendered ineffective by laws or judgments promulgated'],
 'NCC 19': ['act with justice, give everyone his due, and observe honesty and good faith'],
 'NCC 20': ['contrary to law, wilfully or negligently causes damage'],
 'NCC 21': ['wilfully causes loss or injury to another in a manner that is contrary to morals, good customs or public policy'],
 'NCC 22': ['without just or legal ground, shall return the same'],
 'NCC 29': ['a civil action for damages for the same act or omission may be instituted', 'preponderance of evidence'],
 'NCC 33': ['defamation, fraud, and physical injuries', 'entirely separate and distinct from the criminal action'],
 'ROC111 7': ['previously instituted civil action', 'determines whether or not the criminal action may proceed'],
 'NCC 37': ['Juridical capacity, which is the fitness to be the subject of legal relations, is inherent', 'Capacity to act, which is the power to do acts with legal effect'],
 'NCC 40': ['the conceived child shall be considered born for all purposes that are favorable to it', 'born later with the conditions specified'],
 'NCC 41': ['alive at the time it is completely delivered', 'less than seven months', 'dies within twenty-four hours'],
 'NCC 42': ['Civil personality is extinguished by death'],
 'NCC 43': ['presumed that they died at the same time'],
 'FC 2': ['Legal capacity of the contracting parties who must be a male and a female', 'Consent freely given in the presence of the solemnizing officer'],
 'FC 3': ['Authority of the solemnizing officer', 'A valid marriage license', 'A marriage ceremony', 'not less than two witnesses of legal age'],
 'FC 4': ['void ab initio, except as stated in Article 35 (2)', 'voidable as provided in Article 45', 'shall not affect the validity of the marriage'],
 'FC 5': ['eighteen years or upwards'],
 'FC 7': ['within the court\'s jurisdiction', 'at least one of the contracting parties belongs to the solemnizing officer\'s church or religious sect'],
 'FC 20': ['valid in any part of the Philippines'],
 'FC 26': ['valid there as such, shall also be valid in this country', 'divorce is thereafter validly obtained abroad by the alien spouse', 'shall have capacity to remarry under Philippine law'],
 'FC 27': ['at the point of death'],
 'FC 34': ['lived together as husband and wife for at least five years', 'without any legal impediment to marry each other'],
 'FC 35': ['below eighteen years of age even with the consent of parents or guardians', 'not legally authorized to perform marriages', 'without license', 'mistake of one contracting party as to the identity of the other'],
 'FC 36': ['psychologically incapacitated to comply with the essential marital obligations', 'even if such incapacity becomes manifest only after its solemnization'],
 'FC 37': ['Between ascendants and descendants of any degree', 'Between brothers and sisters, whether of the full or half blood'],
 'FC 38': ['up to the fourth civil degree', 'killed that other person\'s spouse, or his or her own spouse'],
 'FC 39': ['shall not prescribe'],
 'FC 40': ['on the basis solely of a final judgment declaring such previous marriage void'],
 'FC 41': ['absent for four consecutive years', 'well-founded belief that the absent spouse was already dead', 'an absence of only two years shall be sufficient', 'summary proceeding'],
 'FC 44': ['If both spouses of the subsequent marriage acted in bad faith, said marriage shall be void ab initio'],
 'FC 45': ['existing at the time of the marriage', 'without the consent of the parents, guardian or person having substitute parental authority', 'unsound mind', 'obtained by fraud', 'force, intimidation or undue influence', 'physically incapable of consummating', 'sexually-transmissible disease found to be serious'],
 'FC 46': ['previous conviction by final judgment', 'pregnant by a man other than her husband', 'drug addiction, habitual alcoholism or homosexuality or lesbianism', 'No other misrepresentation or deceit as to character, health, rank, fortune or chastity'],
 'FC 53': ['after compliance with the requirements of the immediately preceding Article'],
 'FC 54': ['shall be considered legitimate'],
 'FC 55': ['more than six years, even if pardoned', 'Sexual infidelity or perversion', 'without justifiable cause for more than one year'],
 'FC 56': ['condoned', 'consented', 'connivance', 'collusion', 'Where both parties have given ground', 'barred by prescription'],
 'FC 57': ['within five years from the time of the occurrence of the cause'],
 'FC 58': ['six months shall have elapsed since the filing of the petition'],
 'FC 63': ['but the marriage bonds shall not be severed', 'shall have no right to any share of the net profits', 'disqualified from inheriting from the innocent spouse by intestate succession'],
 'FC 64': ['even if such designation be stipulated as irrevocable'],
 'FC 66': ['the separation of property and any forfeiture of the share of the guilty spouse already effected shall subsist'],
 'FC 68': ['live together, observe mutual love, respect and fidelity, and render mutual help and support'],
 'FC 75': ['the system of absolute community of property as established in this Code shall govern'],
 'FC 77': ['in writing, signed by the parties and executed before the celebration of the marriage'],
 'FC 84': ['more than one-fifth of their present property'],
 'FC 87': ['shall be void, except moderate gifts', 'persons living together as husband and wife without a valid marriage'],
 'FC 88': ['at the precise moment that the marriage is celebrated'],
 'FC 91': ['all the property owned by the spouses at the time of the celebration of the marriage or acquired thereafter'],
 'FC 92': ['gratuitous title', 'jewelry shall form part of the community property', 'legitimate descendants by a former marriage'],
 'FC 93': ['presumed to belong to the community'],
 'FC 94': ['to the extent that the family may have been benefited', 'insofar as they have redounded to the benefit of the family', 'considered as advances to be deducted from the share of the debtor-spouse', 'solidarily liable for the unpaid balance'],
 'FC 96': ["the husband's decision shall prevail", 'within five years from the date of the contract', 'the disposition or encumbrance shall be void', 'continuing offer'],
 'FC 99': ['Upon the death of either spouse'],
 'FC 101': ['three months'],
 'FC 102': ['divided equally between husband and wife', 'Children below the age of seven years are deemed to have chosen the mother'],
 'FC 103': ['any disposition or encumbrance involving the community property of the terminated marriage shall be void', 'mandatory regime of complete separation of property'],
 'FC 109': ['brought to the marriage as his or her own', 'by gratuitous title', 'right of redemption, by barter or by exchange', 'purchased with exclusive money'],
 'FC 116': ['presumed to be conjugal unless the contrary is proved'],
 'FC 117': ['onerous title during the marriage at the expense of the common fund', 'labor, industry, work or profession', 'net fruits from the exclusive property', 'winnings from gambling or betting', 'losses therefrom shall be borne exclusively by the loser-spouse'],
 'FC 118': ['full ownership was vested before the marriage', 'vested during the marriage'],
 'FC 120': ['more than the value of the property at the time of the improvement', 'shall belong to the conjugal partnership', 'retained in ownership by the owner-spouse'],
 'FC 129': ['divided equally between husband and wife'],
 'FC 134': ['shall not take place except by judicial order'],
 'FC 135': ['civil interdiction', 'judicially declared an absentee', 'loss of parental authority', 'abused that power', 'separated in fact for at least one year and reconciliation is highly improbable'],
 'FC 147': ['capacitated to marry each other', 'owned by them in equal shares', 'care and maintenance of the family and of the household', 'forfeited in favor of their common children'],
 'FC 148': ['actual joint contribution of money, property, or industry', 'in proportion to their respective contributions', 'shall accrue to the absolute community or conjugal partnership existing in such valid marriage'],
 'FC 150': ['Between husband and wife', 'Between parents and children', 'Among other ascendants and descendants', 'Among brothers and sisters, whether of the full or half-blood'],
 'FC 151': ['earnest efforts toward a compromise have been made', 'may not be the subject of compromise'],
 'FC 152': ['constituted jointly by the husband and the wife or by an unmarried head of a family'],
 'FC 153': ['from the time it is occupied as a family residence'],
 'FC 155': ['For nonpayment of taxes', 'For debts incurred prior to the constitution of the family home', 'For debts secured by mortgages on the premises', 'For debts due to laborers, mechanics, architects, builders, materialmen'],
 'FC 158': ['with the written consent of the person constituting the same, the latter\'s spouse, and a majority of the beneficiaries of legal age'],
 'FC 159': ['for a period of ten years or for as long as there is a minor beneficiary'],
 'FC 164': ['conceived or born during the marriage of the parents are legitimate', 'authorized or ratified such insemination in a written instrument'],
 'FC 165': ['conceived and born outside a valid marriage are illegitimate'],
 'FC 166': ['physically impossible for the husband to have sexual intercourse with his wife within the first 120 days of the 300 days', 'biological or other scientific reasons', 'written authorization or ratification of either parent was obtained through mistake, fraud, violence, intimidation, or undue influence'],
 'FC 167': ['although the mother may have declared against its legitimacy'],
 'FC 168': ['born before one hundred eighty days after the solemnization of the subsequent marriage is considered to have been conceived during the former marriage', 'born after one hundred eighty days following the celebration of the subsequent marriage is considered to have been conceived during such marriage'],
 'FC 170': ['within one year from the knowledge of the birth or its recording', 'two years if they should reside in the Philippines; and three years if abroad', 'whichever is earlier'],
 'FC 171': ['die before the expiration of the period', 'without having desisted', 'born after the death of the husband'],
 'FC 172': ['record of birth appearing in the civil register or a final judgment', 'public document or a private handwritten instrument', 'open and continuous possession of the status of a legitimate child', 'Any other means allowed by the Rules of Court and special laws'],
 'FC 173': ['during his or her lifetime', 'five years'],
 'FC 175': ['during the lifetime of the alleged parent'],
 'FC 176': ['surname and shall be under the parental authority of their mother', 'may use the surname of their father', 'one-half of the legitime of a legitimate child'],
 'FC 177': ['not disqualified by any impediment to marry each other', 'below eighteen (18) years of age'],
 'FC 178': ['subsequent valid marriage between parents'],
 'FC 180': ['shall retroact to the time of the child\'s birth'],
 'RA11642 21': ['at least twenty-five (25) years of age', 'at least sixteen (16) years older than the adoptee', 'Spouses shall jointly adopt'],
 'RA11642 22': ['A Filipino of legal age', 'for a period of at least three (3) years'],
 'RA11642 23': ['The adoptee, if ten (10) years of age or over', 'The spouse, if any, of the person adopting or to be adopted'],
 'RA11642 41': ['shall be considered the legitimate child of the adopter for all intents and purposes'],
 'RA11642 47': ['only upon the petition of the adoptee', 'shall not be subject to rescission by the adopter', 'may disinherit the adoptee'],
 'FC 194': ['sustenance, dwelling, clothing, medical attendance, education and transportation', 'even beyond the age of majority'],
 'FC 195': ['The spouses', 'Legitimate ascendants and descendants', 'Legitimate brothers and sisters, whether of full or half-blood'],
 'FC 199': ['The spouse', 'The descendants in the nearest degree', 'The ascendants in the nearest degree', 'The brothers and sisters'],
 'FC 201': ['in proportion to the resources or means of the giver and to the necessities of the recipient'],
 'FC 211': ["the father's decision shall prevail"],
 'FC 213': ['choice of the child over seven years of age', 'No child under seven years of age shall be separated from the mother unless the court finds compelling reasons'],
 'FC 214': ['surviving grandparent'],
 'FC 216': ['The surviving grandparent', 'The oldest brother or sister, over twenty-one years of age', "The child's actual custodian, over twenty-one years of age"],
 'FC 218': ['special parental authority'],
 'FC 219': ['principally and solidarily liable', 'subsidiarily liable', 'exercised the proper diligence'],
 'FC 225': ['without the necessity of a court appointment', 'exceeds P50,000'],
 'FC 228': ['Upon the death of the parents', 'Upon the death of the child', 'Upon emancipation of the child'],
 'FC 229': ['Upon adoption of the child', 'Upon appointment of a general guardian', 'judicial declaration of abandonment'],
 'FC 230': ['civil interdiction', 'automatically reinstated'],
 'FC 232': ['permanently deprived'],
 'FC 233': ['In no case shall the school administrator, teacher or individual engaged in child care exercising special parental authority inflict corporal punishment'],
 'FC 234': ['by the attainment of majority', 'eighteen years'],
 'FC 236': ['Contracting marriage shall require parental consent until the age of twenty-one'],
 'NCC 364': ['principally use the surname of the father'],
 'NCC 370': ['Her maiden first name and surname and add her husband\'s surname', 'Her maiden first name and her husband\'s surname', 'Her husband\'s full name, but prefixing a word indicating that she is his wife'],
 'NCC 371': ['the wife is the guilty party, she shall resume her maiden name and surname', 'If she is the innocent spouse, she may resume'],
 'NCC 372': ['the wife shall continue using her name and surname employed before the legal separation'],
 'NCC 376': ['without judicial authority'],
 'NCC 390': ['After an absence of seven years', 'except for those of succession', 'till after an absence of ten years', 'after the age of seventy-five years, an absence of five years'],
 'NCC 391': ['for all purposes, including the division of the estate among the heirs', 'has not been heard of for four years', 'missing for four years', 'danger of death'],
 'NCC 305': ['in accordance with the order established for support'],
 'NCC 412': ['without a judicial order'],
 'RA9048 1': ['clerical or typographical errors and change of first name or nickname', 'the day and month in the date of birth or sex of a person'],
}

SRC = re.compile(r'\s*\((?:n|\d+[a-z]?(?:-\d+[a-z]?)?)(?:,\s*(?:n|\d+[a-z]?(?:-\d+[a-z]?)?))*\)\s*$')
ITEM = re.compile(r'^\((?:\d+|[a-z])\)\s')
# ages, periods and amounts, set in bold so they can be found at a glance
NUM = r'(?:one|two|three|four|five|six|seven|eight|ten|fifteen|eighteen|twenty-one|twenty-five|thirty|sixty|seventy-five|one hundred eighty|three hundred(?: sixty-five)?)'
KEY = re.compile(r'\b(' + NUM + r'(?: \(\d+\))?(?: \(\d+[a-z]*\))?[- ](?:consecutive |civil )?(?:years?|days|months?|degree)(?: of age)?(?: or over)?'
                 r'|(?:at least|over|below|under) ' + NUM + r'(?: \(\d+\))? years(?: of age)?'
                 r'|P\d[\d,]*|ten per centum \(10%\))')


def short(key):
    s, n = key.split(' ', 1)
    return {'NCC': 'NCC ' + n, 'FC': 'FC ' + n, 'RA11642': 'RA 11642 §' + n, 'ROC111': 'Rule 111 §' + n, 'RA9048': 'RA 9048 §' + n}.get(s, key)


def para(t, hl=(), rows=None):
    t = SRC.sub('', t.strip())
    lead = ''
    m = re.match(r'^([A-Z][^.–—]{2,70}\.)\s*[–—]\s*', t)   # an RA section's own heading ("Who May Adopt. – ")
    if m:
        lead, t = f'<i>{html.escape(m.group(1))}</i> ', t[m.end():]
    mk = ''
    im = ITEM.match(t)
    if im:   # an enumeration's own number, set apart from its text
        tg = enum_pick(rows, im.group(0).strip()[1:-1], t[im.end():]) if rows else None
        mk, t = f'<span class="ps-m">{html.escape(im.group(0).strip())}</span> ' + (enum_chip(tg) + ' ' if tg else ''), t[im.end():]
    e = html.escape(t, quote=False)
    for ph in hl:
        ph = html.escape(ph, quote=False)
        if ph in e:
            e = e.replace(ph, f'\x01{ph}\x02', 1)
    e = KEY.sub(lambda m: f'<b>{m.group(1)}</b>', e)
    e = e.replace('[', '<span class="ps-ed">[').replace(']', ']</span>')
    e = e.replace('\x01', '<mark class="ps-hl">').replace('\x02', '</mark>')
    if rows:   # enumerations run together in one paragraph ("(5) … (6) …")
        e = enum_text(rows, e)
    return mk + lead + e


def build(codal, topics):
    names = {t['key']: t['name'] for t in topics}
    out, words = [], 0
    erows = enum_items(codal)
    for i, (tk, arts) in enumerate(SPEC):
        rows = []
        for a in arts:
            key, picks = (a, None) if isinstance(a, str) else a
            ps = codal[key]['p']
            ps = ps if picks is None else [ps[p] if isinstance(p, int) else p for p in picks]
            words += len(' '.join(ps).split())
            hl, star, er = HL.get(key, ()), key in STARS, erows.get(key)
            body, en = [], []
            for j, p in enumerate(ps):
                if j and ITEM.match(p):
                    en.append(f'<p class="ps-i">{para(p, hl, er)}</p>')
                    continue
                if en:
                    body.append('<div class="ps-en">' + ''.join(en) + '</div>'); en = []
                body.append('<p class="ps-p">' + (f'<b class="ps-k cref" role="button" tabindex="0" data-k="{key}" title="Full text">{short(key)}</b> '
                            + ('<span class="ps-star" title="Key provision">★</span> ' if star else '') if not j else '') + para(p, hl, er) + '</p>')
            if en:
                body.append('<div class="ps-en">' + ''.join(en) + '</div>')
            rows.append(f'<div class="ps-a{" key" if star else ""}">' + ''.join(body) + '</div>')
        out.append(f'<section class="ps-t" data-t="{tk}"><h3><span class="ps-n">{i + 1}</span>{html.escape(names.get(tk, tk))}</h3>' + ''.join(rows) + '</section>')
    head = ('<header class="ps-h"><p class="ps-ey uichrome">Finals · Persons and Family Relations</p><h2>Codal sheet</h2>'
            '<p class="ps-sub">The provisions, parts of provisions and enumerations most likely to be tested, topic by topic, in the words of the law. '
            '“…” marks words left out; bracketed text is an editor\'s note. Ages, periods and amounts are in bold; <mark class="ps-hl">highlighted</mark> words are the parts most often asked; <span class="ps-star">★</span> marks a key provision.</p></header>')
    return f'<article class="psheet" id="psheet">{head}<div class="ps-b">' + ''.join(out) + '</div></article>', words


if __name__ == '__main__':
    import json, sys
    c = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'data/codal.json'))
    cfg = json.load(open('data/course.config.json'))
    h, w = build(c, cfg['topics'])
    print(w, 'words', len(h), 'chars')
