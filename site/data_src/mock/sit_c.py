# Mock-exam situationers, part C: new problems written for this bank, covering topics the recitations skipped.
S = []
def add(id, topic, src, q, *a): S.append({"id": id, "topic": topic, "src": src, "q": q, "a": list(a)})
NEW = "New (written for this bank)"

add("M-57", "names", NEW,
 "Rhea, an illegitimate child, has used her mother's surname since birth. Her father acknowledged her in a public document. Her father now insists that she use his surname, and Rhea, now 17, refuses. May he compel her?",
 "No. The use of the father's surname by an acknowledged illegitimate child is permissive, not mandatory.",
 "Under Art. 176, as amended by R.A. 9255, illegitimate children use the surname of their mother, but they may use the surname of their father if he expressly recognises their filiation in the record of birth, in a public document or in a private handwritten instrument. In Grande v. Antonio, the Court held that the word 'may' makes the use of the father's surname permissive, and the father cannot compel the child to use it. The child's choice and best interest control.",
 "Rhea may keep her mother's surname.")

add("M-58", "adopt", NEW,
 "Spouses Ana, a Filipino, and Ben, an American, both residing in the Philippines, wish to adopt Ana's 10-year-old niece. Ben has lived in the Philippines for only one year. Under R.A. 11642, may they adopt the child domestically?",
 "Yes, if they meet the other qualifications. Ben's five-year residency requirement may be waived because he is married to a Filipino and seeks to adopt jointly with her a relative within the fourth degree of the Filipino spouse.",
 "Under R.A. 11642, Sec. 21(e), a foreign national may adopt if he has been a permanent or habitual resident of the Philippines for at least five years before filing, has the same qualifications as a Filipino adopter, comes from a country with diplomatic relations with the Philippines, and his country will recognise the adoption and allow the child to enter as his adoptee. The residency requirement may be waived for (1) a former Filipino who seeks to adopt a relative within the fourth degree; (2) an alien who seeks to adopt the legitimate child of his Filipino spouse; and (3) an alien married to a Filipino who seeks to adopt jointly with the spouse a relative within the fourth degree of the Filipino spouse.",
 "Ana's niece is related to her in the third degree. Ben, married to Ana, falls under the third exception. Spouses must adopt jointly, except in the cases the law specifies, and they may do so here. The other requirements for a foreign adopter, including recognition of the adoption by his country, still apply. Ana must be at least 25 and at least sixteen years older than the child.")

add("M-59", "support", NEW,
 "Carlo, 24, has finished college but is reviewing for the bar. He asks his father to continue supporting him. Is his father obliged to?",
 "Yes, to a reasonable extent. Support includes the education of a person entitled to it, even beyond the age of majority.",
 "Support comprises everything indispensable for sustenance, dwelling, clothing, medical attendance, education and transportation. The education of the person entitled to support includes schooling or training for some profession, trade or vocation, even beyond the age of majority (Art. 194). Parents and their legitimate children are obliged to support each other (Art. 195).",
 "Bar review is training for a profession, so it falls within the education Art. 194 covers. The amount is proportionate to the father's resources and Carlo's needs (Art. 201), and may be reduced if Carlo can support himself or delays unreasonably.")

add("M-60", "pa", NEW,
 "During a school field trip, Rozanno, a 17-year-old student, injures a classmate. The classmate sues the school, the teacher in charge and Rozanno's parents. Who is liable?",
 "The school, its administrators and the teacher are principally and solidarily liable, and the parents are subsidiarily liable, unless the defendants prove due diligence.",
 "Schools, their administrators and teachers, or the individual, entity or institution engaged in child care, have special parental authority and responsibility over the minor child while under their supervision, instruction or custody (Art. 218). This includes authorised activities inside or outside the school premises, such as field trips. They are principally and solidarily liable for damages caused by the acts or omissions of the unemancipated minor; the parents are subsidiarily liable (Art. 219). They may avoid liability by proving they exercised the proper diligence required under the circumstances.",
 "Rozanno, 17, is still a minor, so Arts. 218 and 219 apply. Had he been 18 or older, these articles would not apply, and only Rozanno would be liable, unless the school or his parents were themselves negligent.")

add("M-61", "eman", NEW,
 "Dina, 19, wants to marry without asking her parents. She also wants to buy a car on credit in her own name. May she do both without her parents?",
 "She may buy the car on her own, but she needs parental consent to marry.",
 "Emancipation takes place upon reaching the age of majority at eighteen, and the emancipated person is qualified for all acts of civil life, save the exceptions established by existing laws in special cases (Art. 234, as amended by R.A. 6809). One such exception is marriage: contracting parties aged 18 to 21 must obtain parental consent (Art. 236, as amended). Without it, the marriage is voidable under Art. 45(1).",
 "Dina, 19, may enter into contracts, including a credit purchase of a car. But to marry, she needs her parents' written consent.")

add("M-62", "funerals", NEW,
 "Luis dies without leaving instructions on his funeral. His widow wants him cremated, while his adult children want him buried in their hometown. Whose wishes prevail?",
 "The widow decides, after consulting the family, unless Luis's religious beliefs settle the form of the funeral.",
 "The duty and the right to make arrangements for the funeral of a relative follow the order established for support under Art. 199 (Art. 305, NCC), so the surviving spouse comes first, followed by the descendants in the nearest degree. The funeral follows the expressed wishes of the deceased. Absent an expression, his religious beliefs or affiliation determine the funeral rites. In case of doubt, the person obliged to make the arrangements decides the form of the funeral after consulting the other members of the family (Art. 307, NCC).",
 "Luis left no instructions. If his religion does not settle whether he should be cremated or buried, the widow decides, after consulting the children.")

add("M-63", "civreg", NEW,
 "Jo's birth certificate states her sex as 'male' because of a clerical error; she has always been female. May she correct it administratively?",
 "Yes. Under R.A. 10172, a clerical or typographical error in the entry of sex may be corrected administratively by the local civil registrar.",
 "R.A. 9048, as amended by R.A. 10172, allows the city or municipal civil registrar to correct clerical or typographical errors in the civil register, including errors in the day and month of birth and the sex of a person, where it is patently clear that there was a clerical or typographical error. The petitioner must submit a medical certification that she has not undergone sex reassignment surgery.",
 "A correction that is not clerical, such as one based on a change of gender identity, requires a judicial proceeding under Rule 108 and is not allowed on that basis alone (Silverio v. Republic). In Republic v. Cagandahan, the Court allowed a change of entry for a person with congenital adrenal hyperplasia in a Rule 108 proceeding.")

add("M-64", "void", NEW,
 "Mara petitions to declare her marriage to Paolo void under Art. 36. She presents no psychiatrist but testifies, with Paolo's sister, about his behaviour since college: chronic lying, total refusal to work, and leaving her and their child for months without a word. Can the petition be granted without expert testimony?",
 "Yes. Expert testimony is no longer required.",
 "In Tan-Andal v. Andal (2021), the Court held that psychological incapacity is a legal, not a medical, concept. It need not be a mental illness or personality disorder, and it may be proven by ordinary witnesses who observed the spouse's behaviour before the marriage. It must be shown that the spouse's personality structure makes it impossible for him to understand and comply with his essential marital obligations, and the incapacity must be grave, existing at the time of the marriage, and incurable in the legal sense of being enduring and persistent with respect to the specific partner. The standard of proof is clear and convincing evidence.",
 "Paolo's sister knew him before the marriage and can attest to the juridical antecedence of his behaviour. If the court finds the evidence clear and convincing that his behaviour reflects a personality structure making him unable to perform his obligations, rather than mere refusal, the petition may be granted.")

add("M-65", "req", NEW,
 "Liza, a Filipino, married Kenji, a Japanese national. Kenji obtained a divorce in Japan. Liza then filed a petition for recognition of the foreign divorce, presenting only a photocopy of the divorce decree. Should the petition be granted?",
 "Not on that evidence. The divorce decree and the Japanese law on divorce must both be proven as facts.",
 "Art. 26, par. 2 allows the Filipino spouse to remarry if a divorce is validly obtained abroad capacitating the alien spouse to remarry. Philippine courts do not take judicial notice of foreign laws and judgments; both must be alleged and proven like any other fact (Garcia v. Recio). The decree and the foreign law, as official records, must be proven by an official publication or by a copy attested by the officer having legal custody, with a certificate from the Philippine embassy or consulate, or by apostille (Rule 132, Secs. 24 and 25).",
 "A photocopy is insufficient. Rather than dismissing outright, courts have remanded such cases to allow the presentation of competent proof of the decree and of Japanese law (Corpuz v. Sto. Tomas).")

add("M-66", "patern", NEW,
 "A child was born 150 days after the wedding of Rina and Tom. Tom, who had been abroad when the child was conceived, wants to impugn the child's legitimacy. Within what period must he file, and on what ground?",
 "He must file within one year from knowledge of the birth or its recording, if he lives in the same city or municipality where the birth took place or was recorded. The ground is physical impossibility of access.",
 "A child conceived or born during the marriage is legitimate (Art. 164). Legitimacy may be impugned only on the grounds in Art. 166, including physical impossibility for the husband to have sexual intercourse with his wife within the first 120 days of the 300 days immediately preceding the birth because he was living separately in such a way that sexual intercourse was not possible (Art. 166(1)(b)). The action must be brought within one year from knowledge of the birth or its recording, two years if the husband resides elsewhere in the Philippines, and three years if he resides abroad (Art. 170).",
 "If Tom was abroad during the entire period of possible conception, that is a ground. He must file within the applicable period. Only the husband, or his heirs in the cases under Art. 171, may impugn.")

add("M-67", "filiat", NEW,
 "Ella, an illegitimate child, sues for recognition by her alleged father after his death, relying on open and continuous possession of the status of an illegitimate child. Will her action prosper?",
 "No. An action based on open and continuous possession of status must be filed during the lifetime of the alleged parent.",
 "Illegitimate children may establish filiation in the same way and on the same evidence as legitimate children (Art. 175). When the action is based on the second paragraph of Art. 172, which includes open and continuous possession of status, it may be brought only during the lifetime of the alleged parent. When it is based on a record of birth or a signed admission under the first paragraph, it may be brought during the child's lifetime.",
 "Ella's alleged father has died, so her action based on possession of status no longer prospers. She may still prove filiation if she has a record of birth signed by him, or an admission in a public document or a signed private handwritten instrument.")

add("M-68", "filiat", NEW,
 "Ana and Ben, both free to marry each other, have a child. They later marry. What is the child's status? Would it differ if Ben had been married to someone else when the child was conceived?",
 "The child is legitimated. If Ben had a legal impediment at the time of conception, the child cannot be legitimated.",
 "Only children conceived and born outside wedlock of parents who, at the time of conception, were not disqualified by any impediment to marry each other, or were so disqualified only because either or both were below eighteen, may be legitimated (Art. 177, as amended by R.A. 9858). Legitimation takes place by a subsequent valid marriage of the parents, and its effects retroact to the time of the child's birth (Arts. 178 and 180).",
 "Ana and Ben were free to marry when the child was conceived, so their marriage legitimates the child. If Ben was then married to another, the impediment of a prior marriage bars legitimation. The child remains illegitimate, though he may be adopted.")
