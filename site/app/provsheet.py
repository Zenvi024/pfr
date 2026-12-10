"""Finals codal sheet: the provisions, parts of provisions and enumerations most likely to be tested, for
every topic, in one printable document (about 5 pages of long bond, two columns).

The text comes from data/codal.json, so it stays verbatim. SPEC lists, per topic, the articles to show.
An entry is either a codal key ("FC 2": the whole article) or (key, picks), where picks is a list of
paragraph indexes and/or replacement strings. A replacement string is the article's own text cut down;
"…" marks where words were left out. Source marks such as "(53a)" are dropped.
"""
import html, re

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
  ('FC 43', [0, "(1) The children of the subsequent marriage conceived prior to its termination shall be considered legitimate …;", "(2) The absolute community of property or the conjugal partnership … shall be dissolved and liquidated, but if either spouse contracted said marriage in bad faith, his or her share of the net profits … shall be forfeited in favor of the common children or, if there are none, the children of the guilty spouse by a previous marriage or in default of children, the innocent spouse;", 3, 4, 5]),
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
 ('ms', ['FC 74', 'FC 75', ('FC 77', ["The marriage settlements and any modification thereof shall be in writing, signed by the parties and executed before the celebration of the marriage. They shall not prejudice third persons unless they are registered …"]), ('FC 80', [0, 1, 2, "(2) With respect to the extrinsic validity of contracts affecting property not situated in the Philippines and executed in the country where the property is located; and", "(3) With respect to the extrinsic validity of contracts entered into in the Philippines but affecting property situated in a foreign country whose laws require different formalities …"]), 'FC 82', 'FC 84', 'FC 86', 'FC 87']),
 ('acp', [
  'FC 88', 'FC 91', 'FC 92', 'FC 93',
  ('FC 94', [0, 1, 2, 3, 4, 5, 6, 7, 8, "(9) Ante-nuptial debts of either spouse other than those falling under paragraph (7) of this Article, the support of illegitimate children of either spouse, and liabilities incurred by either spouse by reason of a crime or a quasi-delict, in case of absence or insufficiency of the exclusive property of the debtor-spouse, the payment of which shall be considered as advances to be deducted from the share of the debtor-spouse upon liquidation of the community; and", 10, 11]),
  ('FC 96', ["The administration and enjoyment of the community property shall belong to both spouses jointly. In case of disagreement, the husband's decision shall prevail, subject to recourse to the court by the wife for proper remedy, which must be availed of within five years from the date of the contract implementing such decision.", "In the event that one spouse is incapacitated or otherwise unable to participate in the administration …, the other spouse may assume sole powers of administration. These powers do not include disposition or encumbrance without authority of the court or the written consent of the other spouse. In the absence of such authority or consent, the disposition or encumbrance shall be void. However, the transaction shall be construed as a continuing offer … perfected … upon the acceptance by the other spouse or authorization by the court before the offer is withdrawn …."]),
  'FC 99',
  ('FC 100', [0, 1, 2, "(3) In the absence of sufficient community property, the separate property of both spouses shall be solidarily liable for the support of the family. …"]),
  ('FC 101', ["If a spouse without just cause abandons the other or fails to comply with his or her obligations to the family, the aggrieved spouse may petition the court for receivership, for judicial separation of property or for authority to be the sole administrator …", "… The spouse who has left the conjugal dwelling for a period of three months or has failed within the same period to give any information as to his or her whereabouts shall be prima facie presumed to have no intention of returning to the conjugal dwelling."]),
  ('FC 102', [0, 2, "(4) The net remainder of the properties of the absolute community shall constitute its net assets, which shall be divided equally between husband and wife, unless a different proportion or division was agreed upon in the marriage settlements, or unless there has been a voluntary waiver of such share … For purpose of computing the net profits subject to forfeiture …, the said profits shall be the increase in value between the market value of the community property at the time of the celebration of the marriage and the market value at the time of its dissolution.", 5, "(6) … the conjugal dwelling and the lot on which it is situated shall be adjudicated to the spouse with whom the majority of the common children choose to remain. Children below the age of seven years are deemed to have chosen the mother, unless the court has decided otherwise. …"]),
  ('FC 103', ["… If no judicial settlement proceeding is instituted, the surviving spouse shall liquidate the community property either judicially or extra-judicially within one year from the death of the deceased spouse. If upon the lapse of the said period, no liquidation is made, any disposition or encumbrance involving the community property of the terminated marriage shall be void.", 2]),
 ]),
 ('cpg', [
  ('FC 106', ["Under the regime of conjugal partnership of gains, the husband and wife place in a common fund the proceeds, products, fruits and income from their separate properties and those acquired by either or both spouses through their efforts or by chance, and, upon dissolution …, the net gains or benefits obtained by either or both spouses shall be divided equally between them, unless otherwise agreed in the marriage settlements."]),
  'FC 109', 'FC 116', ('FC 117', [0, 1, 2, 3, "(4) The share of either spouse in the hidden treasure …;", 5, 6, 7]),
  ('FC 118', ["Property bought on installments paid partly from exclusive funds of either or both spouses and partly from conjugal funds belongs to the buyer or buyers if full ownership was vested before the marriage and to the conjugal partnership if such ownership was vested during the marriage. …"]),
  ('FC 120', ["When the cost of the improvement made by the conjugal partnership and any resulting increase in value are more than the value of the property at the time of the improvement, the entire property of one of the spouses shall belong to the conjugal partnership, subject to reimbursement of the value of the property of the owner-spouse at the time of the improvement; otherwise, said property shall be retained in ownership by the owner-spouse, likewise subject to reimbursement of the cost of the improvement.", "In either case, the ownership of the entire property shall be vested upon the reimbursement, which shall be made at the time of the liquidation of the conjugal partnership."]),
  ('FC 124', ["[Same as Art. 96: joint administration; the husband's decision prevails on disagreement, subject to the wife's recourse to court within five years; sole administration does not include disposition or encumbrance without court authority or the written consent of the other spouse; otherwise void, but a continuing offer.]"]),
  ('FC 129', [0, 2, 3, "(4) The debts and obligations of the conjugal partnership shall be paid out of the conjugal assets. In case of insufficiency of said assets, the spouses shall be solidarily liable for the unpaid balance with their separate properties …", 5, "(6) Unless the owner had been indemnified from whatever source, the loss or deterioration of movables used for the benefit of the family, belonging to either spouse, even due to fortuitous event, shall be paid to said spouse from the conjugal funds, if any.", "(7) The net remainder of the conjugal partnership properties shall constitute the profits, which shall be divided equally between husband and wife, unless a different proportion or division was agreed upon in the marriage settlements or unless there has been a voluntary waiver or forfeiture of such share …", 8, "(9) [Conjugal dwelling: same rule as Art. 102(6).]"]),
 ]),
 ('sep', ['FC 134', ('FC 135', [0, 1, 2, 3, 4, 5, 6])]),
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
  ('FC 220', [0, 1, 2, "(3) To provide them with moral and spiritual guidance … (4) … to protect … their physical and mental health … (5) … supervise their activities, recreation and association with others …;", 6, 7, 8]),
  ('FC 225', ["The father and the mother shall jointly exercise legal guardianship over the property of the unemancipated common child without the necessity of a court appointment. In case of disagreement, the father's decision shall prevail, unless there is a judicial order to the contrary.", "Where the market value of the property or the annual income of the child exceeds P50,000, the parent concerned shall be required to furnish a bond … not less than ten per centum (10%) of the value of the property or annual income …"]),
  'FC 228', 'FC 229', 'FC 230',
  ('FC 231', [0, 1, 2, 3, 4, "… If the degree of seriousness so warrants, or the welfare of the child so demands, the court shall deprive the guilty party of parental authority or adopt such other measures as may be proper under the circumstances. …"]),
  'FC 232', 'FC 233',
 ]),
 ('eman', ['FC 234', ('FC 236', [0, 1])]),
 ('names', ['NCC 364', 'NCC 369', 'NCC 370', 'NCC 371', 'NCC 372', 'NCC 373', 'NCC 376']),
 ('absence', ['NCC 390', 'NCC 391']),
 ('funerals', ['NCC 305']),
 ('civreg', ['NCC 412', ('RA9048 1', ["Authority to Correct Clerical or Typographical Error and Change of First Name or Nickname. – No entry in a civil register shall be changed or corrected without a judicial order, except for clerical or typographical errors and change of first name or nickname, the day and month in the date of birth or sex of a person where it is patently clear that there was a clerical or typographical error or mistake in the entry …"])]),
]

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


def para(t):
    t = SRC.sub('', t.strip())
    lead = ''
    m = re.match(r'^([A-Z][^.–—]{2,70}\.)\s*[–—]\s*', t)   # an RA section's own heading ("Who May Adopt. – ")
    if m:
        lead, t = f'<i>{html.escape(m.group(1))}</i> ', t[m.end():]
    e = html.escape(t, quote=False)
    e = KEY.sub(lambda m: f'<b>{m.group(1)}</b>', e)
    e = e.replace('[', '<span class="ps-ed">[').replace(']', ']</span>')
    return lead + e


def build(codal, topics):
    names = {t['key']: t['name'] for t in topics}
    out, words = [], 0
    for i, (tk, arts) in enumerate(SPEC):
        rows = []
        for a in arts:
            key, picks = (a, None) if isinstance(a, str) else a
            ps = codal[key]['p']
            ps = ps if picks is None else [ps[p] if isinstance(p, int) else p for p in picks]
            words += len(' '.join(ps).split())
            body, first = [], True
            for p in ps:
                cls = 'ps-i' if ITEM.match(p) and not first else 'ps-p'
                body.append(f'<p class="{cls}">' + (f'<b class="ps-k cref" role="button" tabindex="0" data-k="{key}" title="Full text">{short(key)}</b> ' if first else '') + para(p) + '</p>')
                first = False
            rows.append('<div class="ps-a">' + ''.join(body) + '</div>')
        out.append(f'<section class="ps-t" data-t="{tk}"><h3><span class="ps-n">{i + 1}</span>{html.escape(names.get(tk, tk))}</h3>' + ''.join(rows) + '</section>')
    head = ('<header class="ps-h"><p class="ps-ey uichrome">Finals · Persons and Family Relations</p><h2>Codal sheet</h2>'
            '<p class="ps-sub">The provisions, parts of provisions and enumerations most likely to be tested, topic by topic, in the words of the law. '
            '“…” marks words left out; bracketed text is an editor\'s note. Ages, periods and amounts are in bold.</p></header>')
    return f'<article class="psheet" id="psheet">{head}<div class="ps-b">' + ''.join(out) + '</div></article>', words


if __name__ == '__main__':
    import json, sys
    c = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'data/codal.json'))
    cfg = json.load(open('data/course.config.json'))
    h, w = build(c, cfg['topics'])
    print(w, 'words', len(h), 'chars')
