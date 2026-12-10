# Mock-exam situationers, part A (laws to voidable). Each item: id, topic, src, q (facts and call), a (model answer paragraphs).
S = []
def add(id, topic, src, q, *a): S.append({"id": id, "topic": topic, "src": src, "q": q, "a": list(a)})

add("M-1", "laws", "Recit",
 "A law is silent on when it takes effect. It appears in the issue of the Official Gazette dated October 4, 2026, but that issue is released to the public only on October 20, 2026. When does the law take effect?",
 "The law takes effect on November 4, 2026, fifteen days after October 20, 2026, the date the Gazette issue was actually released.",
 "Under Art. 2 of the Civil Code, as amended by E.O. 200, a law takes effect after fifteen days following the completion of its publication in the Official Gazette or in a newspaper of general circulation, unless it provides otherwise. Publication is complete only when the public can actually read the law, so the reckoning point is the date of release, not the date printed on the issue (Tañada v. Tuvera).",
 "Here the law was silent, so the fifteen-day rule applies. Counting from the October 20 release, and excluding the first day, the law takes effect on November 4, 2026. If the facts gave only the date on the issue, I would answer that the law takes effect fifteen days after the issue is actually circulated, which may be later than the printed date.")

add("M-2", "laws", "Recit",
 "Congress passes a law that benefits an accused in a pending case. Another law, passed after a man died, gives his illegitimate children successional rights that the law in force at his death did not give them. Does a law always apply retroactively when it is favourable to someone?",
 "No. A favourable law does not automatically apply retroactively when retroactivity would impair vested rights.",
 "Laws have no retroactive effect unless the contrary is provided (Art. 4). Penal laws favourable to the accused are an exception (RPC 22), but even a law that expressly provides for retroactivity cannot impair vested or acquired rights. In Uson v. Del Rosario, the Civil Code's new successional rights for illegitimate children could not apply to an estate whose rights had already vested in the widow when the husband died in 1945, before the Code took effect. The same principle applies to executive acts: in Trillanes IV v. Medialdea (2024), revoking an amnesty already granted operated like an ex post facto measure against rights that had vested.",
 "So the accused may invoke the favourable penal law, but the illegitimate children cannot invoke the new law against the heirs whose rights vested at the decedent's death.")

add("M-3", "laws", "Uribe midterm (suggested answer)",
 "A married B. During that marriage, A married C. A complaint for bigamy is filed against A. At that time, a civil action for the annulment of one of A's marriages is pending. A moves to suspend the criminal case on the ground of a prejudicial question. Should the motion be granted?",
 "It depends on which marriage is being annulled and on what ground. The motion should be granted only if the civil case attacks the second marriage on a ground that would negate A's voluntary consent to it.",
 "A prejudicial question exists when the civil case involves an issue similar or intimately related to the issue in the criminal case, and the resolution of that issue determines whether the criminal action may proceed (Rule 111, Sec. 7; Art. 36). In bigamy, a prejudicial question exists if the accused sues to annul the second marriage because his own consent to it was obtained through force or intimidation: if that is proven, he did not voluntarily contract it, and an element of the crime is missing (Merced v. Diez). It does not exist when the second spouse is the one who sues and the accused does not claim his consent was vitiated (Donato v. Luna).",
 "If the pending action is for the annulment of the first marriage, there is no prejudicial question. A voidable marriage is valid until annulled, so the first marriage was subsisting when A contracted the second, and the crime was already consummated. A later annulment does not erase it.",
 "Thus, the motion is granted only if A himself sued to annul the second marriage on the ground that his consent to it was vitiated; otherwise it should be denied.")

add("M-4", "persons", "Recit (modified 2003 Bar)",
 "A, a pregnant bus passenger, is injured because of the driver's reckless driving and later suffers a miscarriage. She sues the bus company for indemnity for the death of her unborn child. Will the action prosper?",
 "The claim for indemnity for the death of the foetus will not prosper, but A may recover damages in her own right, including moral damages.",
 "The conceived child is considered born for all purposes favourable to it, provided it is born later with the conditions in Art. 41 (Art. 40). Under Art. 41, a foetus is considered born if it is alive when completely delivered from the mother's womb. A foetus that dies in the womb never acquires civil personality. In Geluz v. CA, the Court held that no indemnity for the death of the foetus may be recovered on its behalf, since it never had personality, and its parents cannot claim as its heirs.",
 "Here the foetus died before delivery, so no action for its death exists. A, however, may recover for her own injuries, and moral damages for her physical suffering and for the illegal arrest of her normal course of motherhood (Geluz). The action prospers only to that extent.")

add("M-5", "persons", "Recit",
 "A and B are passengers of a hijacked aeroplane forced to land in Libya instead of NAIA. B, who is eight months pregnant, later gives birth on the plane, but the child dies five minutes after birth. Did the child acquire juridical personality?",
 "Yes. The child acquired juridical personality.",
 "For civil purposes, a foetus is considered born if it is alive at the time it is completely delivered from the mother's womb. The 24-hour survival requirement applies only if the foetus had an intra-uterine life of less than seven months (Art. 41).",
 "The child had an intra-uterine life of eight months, so it only had to be born alive. It was completely delivered alive and lived five minutes. That is enough: it acquired personality at birth, and it lost personality at death (Art. 42), five minutes later. Whatever rights vested in it during those five minutes passed to its own heirs.")

add("M-6", "persons", "Uribe midterm (suggested answer)",
 "A, 56 years old, and his son B, who was married to C, both died in a vehicular accident. There is no proof of who died first. Who is presumed to have survived?",
 "It depends on the purpose for which survivorship must be determined.",
 "If the question arises in a succession case between A and B, Art. 43 applies: absent proof, both are presumed to have died at the same time, and there is no transmission of rights from one to the other.",
 "For any other purpose, the presumptions in Rule 131, Sec. 3(jj) of the Rules of Court apply. Both A (56) and B (a married adult, so at least 18) are above 15 and below 60. If both are of the same sex, the older is presumed to have survived; if the sexes differ, the male is presumed to have survived.",
 "B, a son, is male. If A is B's father, both are male, so A, the older, is presumed to have survived. If A is B's mother, the sexes differ, so B is presumed to have survived. For succession between them, however, they are presumed to have died at the same time.")

add("M-7", "human", "Recit",
 "A promised to marry B, but married C instead. B sues A for damages for breach of promise to marry. Will the action prosper?",
 "Not on the mere breach of the promise, but it may prosper if B proves that A's conduct went beyond a mere breach and was contrary to good customs.",
 "A mere breach of promise to marry is not an actionable wrong; Congress deliberately omitted provisions making it so (Hermosisima v. CA). However, under Art. 21, any person who wilfully causes loss or injury to another in a manner contrary to morals, good customs or public policy must compensate the latter. In Wassmer v. Velez, the groom walked out two days before a wedding for which the licence had been obtained, invitations had been sent, and the dress and the reception had been paid for. The Court held this palpably contrary to good customs and awarded actual and moral damages.",
 "Thus, if B shows only that A did not marry her, the action fails. If B shows that A wilfully and needlessly humiliated her, or caused her to incur expenses for a wedding that he abandoned at the last moment, she may recover actual and moral damages under Art. 21.")

add("M-8", "req", "Recit",
 "A, a 17-year-old widower and member of a popular boy band, and B, his 18-year-old girlfriend, both Filipinos, secretly marry in Hong Kong, where the marriage is valid. B later files a petition in the Philippines to declare the marriage void. Will it prosper?",
 "Yes. The marriage is void, so the petition will prosper.",
 "Under Art. 26, par. 1, a marriage solemnized abroad that is valid where celebrated is also valid in the Philippines, except those prohibited under Arts. 35(1), (4), (5) and (6), 36, 37 and 38. Art. 35(1) declares void a marriage contracted by any party below eighteen years of age, even with parental consent. Moreover, a Filipino's legal capacity is governed by Philippine law wherever he is (Art. 15).",
 "A was 17 when he married. The marriage falls under the first exception in Art. 26 and is void here even though it is valid in Hong Kong. His being a widower does not change this, since capacity depends on age. B's petition will prosper.")

add("M-9", "req", "Uribe midterm (suggested answer)",
 "Anton and Beth, both Filipinos, married in Baguio in 1999 and then worked as nurses in California. In 2011 Beth obtained a divorce there. In 2012 Anton became a US citizen. In January 2013 Beth married Charlie. Beth died in 2022. Her heirs claim the marriage to Charlie is void because Beth, the Filipino spouse, was the one who obtained the divorce. Is the claim tenable?",
 "The claim is tenable, but not for the reason the heirs give.",
 "The heirs' reason is wrong. In Republic v. Manalo, the Court held that Art. 26, par. 2 applies even if it was the Filipino spouse who obtained the divorce abroad; what matters is that a divorce validly obtained abroad capacitates the alien spouse to remarry.",
 "The claim is nonetheless correct because Art. 26, par. 2 requires a marriage between a Filipino and a foreigner at the time the divorce is obtained. Under Republic v. Orbecido III, the reckoning point is the citizenship of the parties when the divorce is obtained abroad. In 2011, both Anton and Beth were still Filipinos, and Anton became an American only in 2012. Philippine law, which binds both of them (Art. 15), did not recognise that divorce, so the first marriage subsisted.",
 "Beth therefore had no capacity to remarry in 2013. Her marriage to Charlie is bigamous and void under Art. 35(4).")

add("M-10", "req", "Uribe midterm (suggested answer)",
 "Stephen, 17, a foreigner, and Alex, 22, a Filipino, both residing in Manila, apply for a marriage licence on February 1, 2019. Stephen submits no certificate of legal capacity. The licence is issued without parental consent or advice. On June 8, 2019, an RTC judge of Manila marries them on a Boracay beachfront without any written request from the parties. Is the marriage valid? Are there irregularities?",
 "The marriage may be valid, depending on Stephen's national law and on whether the licence was still effective. There are several irregularities, none of which affects validity.",
 "Stephen's capacity is governed by his national law, not by Art. 35(1), which binds Filipinos (Art. 15 applied by analogy; Art. 21 requires a certificate of legal capacity from his diplomatic or consular officials). If his national law allows a 17-year-old to marry, his age is no impediment. Alex, at 22, did not need parental consent but needed parental advice (Art. 15, FC). The lack of advice suspends the issuance of the licence for three months; it does not void the marriage.",
 "The irregularities are: (1) the licence was issued without Stephen's certificate of legal capacity and without proof that advice was sought, both irregularities in the formal requisite of a licence (Art. 4, par. 3); (2) the judge solemnized the marriage outside his territorial jurisdiction, which is an irregularity, not a lack of authority (Navarro v. Domagtoy); and (3) the venue was not the judge's chambers or open court, and there was no written request from the parties (Art. 8).",
 "One more fact must be checked. A licence is valid for 120 days from issue (Art. 20). If it was issued after the ten-day posting, around February 11, it was still effective on June 8. If it had expired, the marriage would be void for lack of a licence (Art. 35(3)). Subject to these two points, the marriage is valid, and the officials and parties are liable for the irregularities.")

add("M-11", "req", "Recit",
 "X and Y are married in Trelli's Restaurant in Quezon City by a judge of Pangasinan. What is the status of the marriage?",
 "The marriage is valid, but irregularities attend it.",
 "A judge's authority to solemnize marriages is limited to his court's territorial jurisdiction (Art. 7(1)). But a judge who solemnizes a marriage outside it acts irregularly; the marriage remains valid, and only the judge may be held administratively liable (Navarro v. Domagtoy; Art. 4, par. 3). In addition, Art. 8 requires that marriages be solemnized publicly in the judge's chambers or in open court, except in articulo mortis, in remote places, or where both parties request in a sworn statement a different venue.",
 "Here, the judge of Pangasinan married X and Y in Quezon City, outside his jurisdiction, and in a restaurant, with no indication of a written request. Both are irregularities. The marriage is valid; the judge is administratively liable.")

add("M-12", "req", "Recit",
 "A and B are passengers of a hijacked aeroplane forced to land in Libya. A suffers a heart attack. B, 18, asks the assistant pilot to marry them, and he does while the plane is in flight. A dies before the plane lands. No licence was obtained, B had no parental consent, and no marriage certificate was signed. A's parents sue to annul or declare void the marriage. Will the action prosper?",
 "The action will most likely not prosper, but the solemnizing officer's authority is the weak point.",
 "On the licence: a marriage in articulo mortis between passengers solemnized by the airplane chief while in flight needs no licence (Arts. 27 and 31). A was at the point of death from a heart attack and in fact died before landing, so the exemption applies.",
 "On authority: Art. 31 names the airplane chief, so an assistant pilot ordinarily has no authority. The stronger argument, accepted in class, is that the assistant pilot was the airplane chief at the time, because the hijackers held the chief pilot and he was in command of the aircraft. B's good faith under Art. 35(2) helps only if it rests on a mistake of fact, such as believing he was the pilot in command. A belief that any pilot may solemnize marriages is a mistake of law, which excuses no one (Art. 3, NCC).",
 "On parental consent: lack of consent for a party aged 18 to 21 makes the marriage only voidable (Art. 45(1)), and the action belongs to B's parents, not A's. In any case, a voidable marriage cannot be attacked after the death of a spouse; the marriage was dissolved by A's death. On the certificate: a marriage certificate is not an essential or formal requisite. The marriage may be proved by the testimony of the officer, B, or other witnesses.",
 "If the authority argument holds, the marriage is valid and the action fails. Note also that only a spouse may file a direct petition for nullity (A.M. No. 02-11-10-SC, Sec. 2(a); Carlos v. Sandoval). A's parents, as his heirs, may raise the nullity only collaterally, such as in the settlement of A's estate.")

add("M-13", "req", "Uribe midterm (suggested answer)",
 "X, 23, and Y, 19, both residents of Quezon City, apply for a marriage licence in Manila on January 5, 2016. An RTC judge of Makati marries them in Marikina on May 12, 2016. X later sues to annul the marriage because the judge solemnized it outside his court's jurisdiction. Will the action prosper?",
 "No. The ground alleged is not a ground for annulment, and it does not even make the marriage void.",
 "The grounds for annulment are exclusively those in Art. 45. A judge's solemnizing a marriage outside his territorial jurisdiction is not among them. It is an irregularity in the formal requisite of authority. It does not affect validity, and the judge may be held administratively liable (Art. 4; Navarro v. Domagtoy).",
 "The other facts also show only irregularities: the licence was obtained in Manila rather than where either party resides (Art. 9). The 127 days between application and marriage do not void the licence, because the 120 days run from issuance, which comes after the ten-day posting (Art. 20). Y, 19, needed parental consent (Art. 14). If it was absent, the marriage is voidable under Art. 45(1), but only at the instance of Y or her parents, not X. The action will not prosper.")

add("M-14", "req", "Recit",
 "A 19-year-old applicant fails to submit parental consent. After the ten-day posting, the local civil registrar refuses to issue the marriage licence. Was the refusal proper?",
 "No. The registrar must issue the licence once the period of publication lapses, unless a court orders otherwise.",
 "Art. 18 provides that if the registrar learns of any impediment to the marriage, he shall note it down in the application, but he shall nonetheless issue the licence after the completion of the period of publication, unless ordered otherwise by a competent court at his own instance or that of any interested party. His duty to issue is ministerial. As for parental consent, Art. 14 requires it for parties aged 18 to 21, but lack of it makes a marriage only voidable.",
 "The registrar should have noted the lack of consent and issued the licence. If he wished to prevent the marriage, his remedy was to ask a court to enjoin its issuance. Note, however, that the licence of a party who needs parental advice and fails to obtain it is not issued until three months after publication (Art. 15). That rule concerns advice for parties aged 21 to 25, not consent.")

add("M-15", "req", "Uribe midterm (suggested answer)",
 "X and Y married in 1975. Months later, X began living with Z as husband and wife. Y died in 1987. In 1988, after six years of cohabitation, X and Z married without a licence on the strength of an affidavit that they had lived together for at least five years. What is the status of the marriage of X and Z?",
 "The marriage is void for lack of a marriage licence.",
 "A marriage of a man and a woman who have lived together as husband and wife for at least five years and have no legal impediment to marry each other is exempt from the licence requirement (Art. 34, FC; Art. 76, NCC). In Niñal v. Bayadog, the Court held that the five-year cohabitation must be a period of legal union had it not been for the absence of the marriage, so the parties must have had no impediment throughout the five years. The period must also immediately precede the marriage.",
 "X was married to Y until Y died in 1987. At most, X and Z cohabited for about one year without impediment before their 1988 marriage. Their six years together do not count, because X was still married for most of them. The exemption does not apply, and the marriage, contracted without a licence, is void. Had Y died more than five years before the marriage, and had X and Z continued to live together, the marriage would have been valid.")

add("M-16", "absence", "Recit",
 "B's husband A, a soldier of the AFP, has been missing for 15 years. To claim his burial and pension benefits from the AFP, B files a petition to declare A presumptively dead under Art. 41 of the Family Code. (a) Will the petition prosper? (b) Would your answer change if B wanted to remarry? (c) If the RTC grants the petition, may the Republic appeal?",
 "(a) No. (b) Yes, if B shows a well-founded belief that A is dead. (c) No, because the remedy is certiorari.",
 "(a) A judicial declaration of presumptive death under Art. 41 is available only for the purpose of contracting a subsequent marriage. For other purposes, such as claiming benefits, the presumptions of death under Arts. 390 and 391 of the Civil Code arise by operation of law, without a court declaration. A person in the armed forces who took part in war and has been missing for four years is presumed dead (Art. 391(2)). A petition to declare A presumptively dead for benefits will not prosper. B may simply claim the benefits from the AFP on the strength of the presumption.",
 "(b) For remarriage, Art. 41 requires that the absent spouse have been missing for four consecutive years (or two years in danger of death) and that the present spouse have a well-founded belief that the absent spouse is dead. Jurisprudence requires a diligent and active search, such as inquiries with relatives, hospitals, the AFP and his unit, not a passive or incidental one (Republic v. Cantor). If B proves this, the petition will prosper.",
 "(c) A petition under Art. 41 is a summary proceeding, and the judgment is immediately final and executory (Art. 247). An ordinary appeal is not available. The remedy is a petition for certiorari under Rule 65 to the Court of Appeals on the ground of grave abuse of discretion (Republic v. Cantor).")

add("M-17", "void", "Recit",
 "A and B are married with three children. Against A's wishes, B takes a four-year contract in Singapore, and they talk constantly. Three years later, A obtains a judicial declaration of B's presumptive death and marries C, a high-school friend. B returns on January 1, 2025. On September 15, 2025, C gives birth. B asks your advice on A and C's marriage and the child. What will you advise?",
 "I would advise B that A's second marriage is void, that she may have it declared so, and that the child is illegitimate but presumed to be A's.",
 "A subsequent marriage under Art. 41 is valid only if the present spouse acted in good faith, with a well-founded belief that the absent spouse was dead. A, who was in constant contact with B, knew she was alive. The declaration was obtained through fraud, and A was in bad faith. A marriage that does not meet Art. 41 is void as bigamous (Art. 35(4)). If both A and C were in bad faith, it is also void under Art. 44.",
 "B may (1) file an action to annul the judgment declaring her presumptively dead on the ground of extrinsic fraud, under Rule 47 (Santos v. Santos); and (2) seek a declaration of nullity of the second marriage. The affidavit of reappearance under Art. 42 is not the right remedy because it presupposes a valid subsequent marriage contracted in good faith. B may also file a criminal complaint for bigamy against A.",
 "As to the child, born of a void marriage that is not under Art. 36 or 53, the child is illegitimate (Art. 165). The effects of Art. 43, such as forfeiture of A's share of the net profits and his disqualification to inherit from the innocent spouse, may be invoked in B's favour as the innocent spouse.")

add("M-18", "void", "Recit",
 "A and B married and had three children. A died. B married C. B then died. In the settlement of B's estate, A's heirs argue that B and C's marriage is void because the presumptive legitimes of the children of the first marriage were never delivered. Is the claim tenable?",
 "No. The claim is not tenable.",
 "Arts. 52 and 53 require the partition and distribution of the properties and the delivery of the children's presumptive legitimes, recorded in the civil registry and the registries of property, before a person whose marriage has been annulled or declared void may remarry. Otherwise, the subsequent marriage is void. These provisions apply only when the earlier marriage ended by a judgment of annulment or of absolute nullity.",
 "B's first marriage ended with A's death, not by judgment. Arts. 52 and 53 do not apply. Instead, Art. 103 applies: the surviving spouse must liquidate the community property within one year of the death; if she remarries without liquidating, a mandatory regime of complete separation of property governs the subsequent marriage. The second marriage remains valid.")

add("M-19", "void", "Recit",
 "Your client's spouse files a petition to declare their marriage void on the ground of your client's psychological incapacity. (a) How will you defend your client? (b) An expert witness testifies that your client is psychologically incapacitated. (c) The petitioner presents as witnesses the couple's children and their household helper.",
 "I would attack the petitioner's evidence on the three elements of psychological incapacity: gravity, juridical antecedence and incurability.",
 "(a) Psychological incapacity is a legal concept, not a medical illness. It must be shown that the spouse's personality structure makes it impossible for him or her to understand and comply with the essential marital obligations, and that this existed at the time of the marriage (Tan-Andal v. Andal). I would show that my client has understood and performed the essential obligations, and that any failures are due to refusal, neglect, immaturity or ordinary marital conflict, which are not psychological incapacity. Mere difficulty, refusal or neglect is not enough (Republic v. Molina).",
 "(b) Expert testimony is not required, and it is not conclusive. Courts have disregarded expert reports based solely on interviews with the petitioner and the petitioner's relatives, without examining the respondent, because they are one-sided and hearsay as to the respondent's personality. I would cross-examine on the sources of the expert's findings.",
 "(c) The petitioner may prove incapacity through ordinary witnesses who knew the respondent before the marriage (Tan-Andal). Children born during the marriage and a helper hired after the wedding cannot testify to the respondent's personality before the marriage, so their testimony cannot prove juridical antecedence. Proof of incapacity must be clear and convincing, which their testimony alone will not satisfy.")

add("M-20", "void", "Uribe midterm (suggested answer)",
 "Nida and Deogracias, college sweethearts, have a son, Mikael. When Mikael is three, both parents die in a car accident while planning their wedding. Nina, Nida's unmarried sister, later adopts Mikael. Working in the US, Nina has an illegitimate daughter, Maricel, by a married man. Years later, Mikael and Maricel meet and want to marry. May they validly marry?",
 "No. They may not marry each other.",
 "Marriages between collateral blood relatives, whether legitimate or illegitimate, up to the fourth civil degree are void for reasons of public policy (Art. 38(1)).",
 "Mikael is the son of Nida, and Maricel is the daughter of Nida's sister Nina. By blood, they are first cousins, related in the fourth civil degree. The adoption does not sever Mikael's blood relationship with his mother's family, and Maricel's illegitimacy does not matter because Art. 38(1) covers relatives whether legitimate or illegitimate. Their marriage would be void.")

add("M-21", "void", "Recit",
 "A man marries his stepsister in 1988. What is the status of the marriage?",
 "It depends on whether the marriage was celebrated before or after August 3, 1988, when the Family Code took effect.",
 "If celebrated before August 3, 1988, the Civil Code applies, and marriages between stepbrothers and stepsisters are void (Art. 80(7), NCC). If celebrated on or after August 3, 1988, the Family Code applies. Art. 38 voids marriages between step-parents and stepchildren, but not between step-siblings. Since void marriages must be expressly declared, the marriage is valid.",
 "The validity of a marriage is governed by the law in force at the time of its celebration.")

add("M-22", "void", "Recit",
 "Z caused the death of X. In 1988, Z married Y, X's widow. Y died the following day. X and Y's children seek to have Z's marriage to Y declared void. Will the action prosper?",
 "It depends on when the marriage was celebrated and on what is proven about the killing.",
 "First, note the wording: causing someone's death is not the same as killing him. Death may be caused through reckless imprudence or in self-defence. Under the Civil Code, which applies if the marriage was celebrated before August 3, 1988, the marriage is void only if one or both parties have been found guilty of killing the spouse of either of them (Art. 80(6), NCC), which requires a conviction.",
 "Under the Family Code, which applies if the marriage was celebrated on or after August 3, 1988, the marriage is void if one party, with the intention to marry the other, killed that other person's spouse or his or her own spouse (Art. 38(9)). No conviction is required, but the intent to marry must be proven by preponderance of evidence in the nullity case.",
 "Thus, the action prospers under the Civil Code only if Z was convicted of killing X. Under the Family Code, it prospers only if the children prove that Z killed X intending to marry Y.")

add("M-23", "void", "Recit",
 "A and B, spouses, discover while in Spain that they are first cousins, and they separate. B returns to the Philippines and marries C without a judicial declaration of the nullity of the first marriage. (a) What is the status of B and C's marriage? (b) May B be convicted of bigamy?",
 "(a) Void. (b) No, under the current doctrine.",
 "(a) For purposes of remarriage, the absolute nullity of a previous marriage may be invoked only on the basis of a final judgment declaring it void (Art. 40). B married C without that judgment, so the second marriage is void (Arts. 40, 52 and 53).",
 "(b) In Pulido v. People (2021), the Court abandoned the rule that a void first marriage must be judicially declared void before it can be a defence in bigamy. A first marriage void ab initio is not a valid marriage that can support a bigamy conviction; Art. 40 applies only to remarriage. B and A were first cousins, so their marriage was void under Art. 38(1). B may raise its nullity as a defence even without a prior judicial declaration.")

add("M-24", "void", "Recit",
 "A files a petition to declare void her supposed marriage to B, alleging she has never met B and never married anyone. A marriage certificate bearing her name exists, apparently because someone used her identity. Is a petition for declaration of nullity the right remedy?",
 "No. The proper remedy is a petition to cancel or correct the entry in the civil register under Rule 108.",
 "A declaration of nullity presupposes a marriage, even a void one, that the petitioner actually contracted. When the petitioner claims she never married at all because her identity was used, there is no marriage to declare void. In Republic v. Olaybar, the Court allowed the cancellation of the wife-portion entries of a marriage certificate in an adversarial Rule 108 proceeding, since the petition sought to correct a false record, not to nullify a marriage.",
 "A should file a petition under Rule 108 to cancel the entries, impleading the civil registrar and all interested parties, including B.")

add("M-25", "voidable", "Recit",
 "A and B married on January 1, 2020. Three months later, A admitted to B that he has a sexually transmissible disease. They continued living together, and B gave birth two years after the wedding. On February 14, 2025, B sues to annul the marriage. Will the action prosper?",
 "No. On either ground, the action fails.",
 "Fraud: concealment of a sexually transmissible disease, regardless of its nature, existing at the time of the marriage, is fraud (Art. 46(3)). The action must be filed within five years after the discovery of the fraud (Art. 47(3)). B discovered it on April 1, 2020, so the February 14, 2025 filing was timely. But Art. 45(3) bars the action when the defrauded party, with full knowledge of the facts constituting the fraud, freely cohabited with the other as husband and wife. B continued living with A after learning of the disease and even bore his child. The marriage was ratified.",
 "Affliction with a serious and apparently incurable STD (Art. 45(6)): this ground cannot be ratified, but the action must be filed within five years after the marriage (Art. 47(5)), or by January 1, 2025. B filed on February 14, 2025, too late.",
 "The action will not prosper on either ground.")

add("M-26", "voidable", "Recit",
 "B was 20 when she married A without parental consent. (a) Who may sue to annul the marriage, and until when? (b) Two years after the wedding, while B is still 20, she sues. A argues that she ratified the marriage by cohabiting with him. Is A right?",
 "(a) B's parents, before she turns 21, or B herself, within five years after turning 21. (b) No.",
 "(a) Under Art. 45(1), a marriage contracted by a party aged 18 to 21 without parental consent is voidable. The action may be filed by the parent or guardian having legal charge of the party, at any time before the party reaches 21, or by the party herself within five years after reaching 21 (Art. 47(1)). A, the spouse who was of age, cannot sue on this ground. The marriage is ratified if B, after reaching 21, freely cohabits with A as husband and wife.",
 "(b) Ratification by free cohabitation counts only from the time B reaches 21. Cohabitation while she was still under 21 does not ratify the marriage. B may sue while still under 21, since she is within the period to sue. A's defence fails.")

add("M-27", "voidable", "Recit",
 "A client asks whether she should file for annulment or legal separation. What would you advise her?",
 "It depends on what she wants: to be free to remarry, or to keep the legal protections of a subsisting marriage.",
 "Annulment severs the marriage bond and allows both parties to remarry, but she must have a ground under Art. 45, filed within the period in Art. 47, and not barred by ratification. Legal separation allows the spouses to live apart and dissolves the property regime, but the bond remains, and neither may remarry (Art. 63).",
 "If she wishes to remarry, annulment is the only choice. If she wishes to keep the marriage for religious reasons, to prevent her husband from remarrying, or to remain his compulsory heir, legal separation is preferable. As the innocent spouse, she keeps her right to inherit from him, while he is disqualified from inheriting from her by intestate succession (Art. 63(4)). She may also revoke her donations to him and his designation as her insurance beneficiary (Art. 64). She may also be awarded support (Art. 198), and custody of the minor children (Art. 63(3)).")
