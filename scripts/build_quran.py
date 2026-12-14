#!/usr/bin/env python3
"""Build the Qur'an reader for islam.rootedapp.space.

Source text: Marmaduke Pickthall, *The Meaning of the Glorious Koran* (1930).
Public domain: the translator died in 1936, so the work is out of copyright in
life+70 jurisdictions (since 2007) and in the United States (since 1 January 2026).
Data copy: https://quran-json.risanb.com/translations/en-pickthall/quran.json
Chapter metadata (names, Meccan/Medinan, verse counts):
https://quran-json.risanb.com/chapters.json  (Tanzil.net, CC BY 3.0)

Run:  python3 scripts/build_quran.py
Writes: islam/quran.html and islam/sura-001.html ... islam/sura-114.html
"""
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "quran")
OUT = os.path.join(ROOT, "islam")

TRANSLATOR = "Marmaduke Pickthall"
TRANSLATION = "The Meaning of the Glorious Koran"
YEAR = "1930"
SOURCE = "https://quran-json.risanb.com/translations/en-pickthall/quran.json"

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://islam.rootedapp.space/{file}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="article">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400..700;1,400..700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/compare.css">
</head>
<body>
<div class="container">

  <header class="site-header">
    <a class="logo" href="index.html"><span class="dot"></span>Islam Rooted</a>
    <nav class="site-nav" aria-label="Section">
      <a href="index.html">Home</a>
      <a href="quran.html"{quran_here}>Qur'an</a>
      <a href="tawrat.html">Tawrat</a>
      <a href="zabur.html">Zabur</a>
      <a href="injil.html">Injil</a>
      <a href="suhuf.html">Scrolls</a>
      <a href="https://apologetics.rootedapp.space/">All traditions</a>
    </nav>
  </header>

  <nav class="crumb" aria-label="Breadcrumb">
    <a href="https://apologetics.rootedapp.space/">Apologetics</a><span>&rsaquo;</span>
    <a href="index.html">Islam</a><span>&rsaquo;</span>
    <a href="quran.html">Qur'an</a>{crumb_tail}
  </nav>
"""

FOOT = """  <footer class="site-footer">
    <span>Rooted Apologetics · <a href="https://apologetics.rootedapp.space/">all traditions</a></span>
    <span>Qur'an: Pickthall (1930), public domain. Bible: Living Legacy Translation.</span>
  </footer>
</div>
<script src="assets/compare.js" defer></script>
</body>
</html>
"""


def esc(text):
    return html.escape(text, quote=False)


_bible_cache = {}


def bible(slug, chapter, verse):
    """Return one verse of the Living Legacy Translation, escaped."""
    key = (slug, chapter)
    if key not in _bible_cache:
        with open(os.path.join(ROOT, "json", "llt", slug, f"{chapter}.json"), encoding="utf-8") as fh:
            _bible_cache[key] = {v["number"]: v["text"] for v in json.load(fh)["verses"]}
    text = esc(_bible_cache[key][verse].strip())
    if "\u201c" not in text and "\u2018" not in text:
        text = f"\u201c{text}\u201d"
    return text


def bible_link(slug, chapter, label):
    return f'<a href="https://llt.rootedapp.space/bible/{slug}/{chapter}/">{label}</a>'


# ── Curated introductions for the best-known suras ─────────────────────────
INTROS = {
    1: "The opening prayer of the Qur'an and the most recited passage in Islam. Muslims say it in every unit of the five daily prayers and at the start of most religious acts. It moves from praise, to worship, to a request for guidance.",
    2: "The longest sura, and the one that sets out the Qur'an's teaching on law, belief and community. It opens with a description of three kinds of people — the faithful, the unbelievers and the hypocrites — then turns to Israel's history, the change of prayer direction to Mecca, fasting, pilgrimage, marriage, money and war. Muslim tradition calls it the tent of the Qur'an.",
    3: "A Medinan sura named for the family of Imran, the father of Mary. Much of it addresses the People of the Scripture, defends the virgin birth of Jesus, and argues that Abraham was neither Jew nor Christian but a monotheist. It also speaks about the battle of Uhud.",
    4: "A Medinan sura on the household and the community: orphans, inheritance, marriage, and the treatment of women. It also answers Christian claims about Jesus and the Trinity, and closes with a call to justice.",
    5: "The last of the great legal suras. It sets out food laws, marriage rules, oaths and punishments, and it speaks at length about the People of the Scripture and the Gospel. It also rejects two Christian formulae about God and Christ.",
    9: "A Medinan sura from the later years, when the Muslim community was strong enough to make treaties and to fight. It deals with the hypocrites, with treaties broken by the other side, and with the claims of Jews and Christians. Many reciters treat it together with sura 8.",
    11: "A sura of prophets and their peoples: Noah, Hud, Salih, Abraham, Lot, Shuayb and Moses. Each story follows a pattern — the messenger warns, the people refuse, judgment comes — and the sura closes by telling the Prophet that God's word will not fail.",
    12: "The story of Joseph, told from beginning to end in one sura. The Qur'an calls it the fairest of stories. It follows Joseph from the pit, to Egypt, to prison, to the treasury, and ends with his family reconciled. Later Muslim writers added details, such as the name Zulaykha for the Egyptian's wife.",
    18: "Four stories and a warning. The companions of the cave, the man with two gardens, Moses and the servant of God, and the two-horned king each show how faith holds under pressure. The sura also answers those who say God has taken a son.",
    19: "A sura of mercy, named for Mary. It tells of the birth of John, the birth of Jesus and the flight of Mary to the east, and it lets the infant Jesus speak. It closes by denying that God has a son.",
    21: "A long Meccan sura on the prophets from Abraham to Jesus. It presents one message carried by every messenger, warns of the Day of Reckoning, and quotes the Psalms in a promise that the righteous will inherit the earth.",
    24: "A Medinan sura on purity, marriage and reputation. It contains the Light Verse, one of the most commented passages in Islam, and rules about modesty, slaves, and the privacy of the home.",
    33: "A Medinan sura on the Prophet's household, adoption, the wives of the Prophet, and the etiquette of visiting him. It contains the verse that calls Muhammad the seal of the prophets and a verse on modest dress.",
    36: "A Meccan sura of the heart of the Qur'an, as Muslim tradition calls it. It argues for the resurrection with signs in nature and with a parable of a city that rejected its messengers.",
    48: "A sura about the treaty at Hudaybiyyah, when the Prophet turned back from Mecca and his companions thought they had lost. The Qur'an calls it a clear victory. It also describes the believers in the Gospel and the Torah.",
    53: "A Meccan sura on revelation and the last things. It opens with an oath by the falling star, denies that the Prophet speaks from his own desire, and rejects the three goddesses of Mecca. It also mentions the scrolls of Moses and Abraham.",
    55: "A litany of God's favours, with the refrain, “Which is it, of the favours of your Lord, that ye deny?” It moves from creation to the gardens of Paradise, and it is often recited for its beauty.",
    61: "A Medinan sura that urges the believers to be one body, promises that God's light will be perfected, and quotes Jesus announcing a messenger to come after him under the name Ahmad.",
    75: "A short Meccan sura on the resurrection of the body. It answers the objector who asks when the Day will be, and it describes the gathering of bones and the reading of the record.",
    87: "A short Meccan sura on the Most High. It commands praise, promises success to the one who purifies himself, and says that this teaching is in the scrolls of Abraham and Moses.",
    96: "By Muslim tradition the first revelation, received in the cave of Hira. It commands the Prophet to read in the name of his Lord, and it speaks of the pen and of a man who thinks himself self-sufficient.",
    98: "A short Medinan sura on the clear proof — the Prophet himself. It describes the People of the Scripture who accept him and those who turn away, and it praises the upright who pray, give alms and fear God.",
    109: "A short Meccan sura of renunciation. The Prophet is told to tell the unbelievers that their religion is theirs and his is his. It is a statement of boundaries, not of indifference.",
    110: "A short Medinan sura announced in the last years of the Prophet's life. It tells him that when God's help and the conquest come, and people enter Islam in crowds, he should praise God and ask forgiveness.",
    112: "The purest statement of God's unity in the Qur'an. It answers the question, what is your God? — one, self-sufficient, unborn and unbegotten, without equal. Muslim tradition calls it equal in reward to a third of the Qur'an.",
    113: "The first of the two suras of refuge. It asks God for protection from the evil of created things, of darkness, of those who blow on knots, and of envy.",
    114: "The second sura of refuge, and the last page of the Qur'an. It asks protection from the whisperer who steals into the hearts of people, from among jinn and humanity.",
}

# ── Curated notes. Anchored to verses. Bible text is read from this library. ──
B = bible
NOTES = {
    1: [
        (1, "context", "The opening phrase",
         "The basmala — <em>bismi-llahi-r-rahmani-r-rahim</em> — opens most suras and stands as verse 1 of this one. In the other suras it is recited before the text but is not numbered as a verse. Muslims say it before meals, journeys, study and work, so it is probably the most spoken sentence in the Muslim world.",
         "Qur'an 1:1; 27:30, where the same phrase opens Solomon's letter."),
        (5, "agreement", "Worship God alone",
         "“Thee alone we worship” states what the Bible also commands: one God, and him alone to be served. See " + bible_link("deuteronomy", 6, "Deuteronomy 6:4") + ", the Shema that Israel recites daily, and " + bible_link("matthew", 22, "Matthew 22:37–40") + ", where Jesus calls love of God and neighbour the whole law. The difference between Islam and Christianity is not whether God is one. It is who the Son is.",
         "Qur'an 1:5; Deuteronomy 6:4; Matthew 22:37–40."),
        (6, "context", "The straight path",
         "“Guide us in the straight path” is a request for direction, not for information. The verse that follows names “those whom Thou hast favoured”, which Muslim commentators read as the prophets, the truthful, the martyrs and the righteous (compare 4:69).",
         "Qur'an 1:6–7; 4:69."),
    ],
    2: [
        (2, "contrast", "A book without doubt",
         "The Qur'an presents itself as the final criterion by which earlier books are judged. The Christian canon has no such single book: it has a library of books, and the church's judgment about that library. Compare the Christian appeal to Scripture in " + B("2-timothy", 3, 16) + " — inspired and useful, but not described as a later book that corrects the earlier ones.",
         "Qur'an 2:2; 2 Timothy 3:16."),
        (87, "agreement", "Jesus and the Holy Spirit",
         "The Qur'an honours Jesus as son of Mary, gives him clear proofs, and says God strengthened him with the holy spirit. The disagreement is not about Jesus' birth, miracles or honour. It is about what happened at the end of his life and who he is (see 4:157).",
         "Qur'an 2:87; compare Luke 1:35; Acts 2:22."),
        (116, "contrast", "A son?",
         "“They say: Allah hath taken (unto Him) a son.” The Qur'an rejects the claim outright, because in its frame a son implies a consort and a body. The Christian answer is not that God took a wife, but that the eternal Word became flesh without ceasing to be God. Compare " + B("john", 1, 14) + " This is a genuine either/or about who Jesus is.",
         "Qur'an 2:116; " + bible_link("john", 1, "John 1") + "."),
        (136, "context", "The chain of revelation",
         "The Muslim confession of faith towards earlier books: we believe in what was revealed to us, to Abraham, Ishmael, Isaac, Jacob, the tribes, Moses, Jesus and the prophets. Islam does not claim a new God. It claims the same God, a later book, and a corrected account of the earlier ones.",
         "Qur'an 2:136; compare 3:84; 4:163."),
        (183, "context", "Fasting",
         "“Fasting is prescribed for you” is the verse that grounds Ramadan. The Qur'an presents fasting as an ancient practice, not a Muslim invention, and the grammar of the verse is a command to the community.",
         "Qur'an 2:183–185."),
        (255, "context", "The Throne Verse",
         "Ayat al-Kursi, the Throne Verse, is the best known verse in the Qur'an after the opening. It describes a God who neither slumbers nor sleeps, whose knowledge covers all things and whose throne fills the heavens and the earth. It is recited for protection and at the end of prayer.",
         "Qur'an 2:255; the image is close to Psalm 121:4."),
        (256, "context", "No compulsion",
         "“There is no compulsion in religion.” Muslim jurists applied this to the dhimmis, the protected communities, rather than to a modern doctrine of religious liberty. Read with 9:29 and with the constitution of Medina, it is one text in a larger debate, not a slogan that settles it.",
         "Qur'an 2:256; 9:29; 109:6."),
    ],
    3: [
        (3, "context", "Tawrat and Injil",
         "The Qur'an says God sent down the Torah (Tawrat) and the Gospel (Injil) before the Qur'an, and that the Qur'an confirms them. Muslims therefore do not say the Bible is worthless. They say it was true when given, and that the Qur'an is the trustworthy standard now.",
         "Qur'an 3:3–4; 5:46–48."),
        (45, "agreement", "The virgin birth",
         "The Qur'an affirms that Jesus was conceived without a father, by God's command, and born of Mary. The Gospels say the same: the angel tells Mary that the Holy Spirit will come upon her, and that the child will be called the Son of God (" + bible_link("luke", 1, "Luke 1:35") + "). This is one of the clearest agreements between the Qur'an and the Gospels. The disagreement comes at the next step: what that makes him.",
         "Qur'an 3:45–49; Luke 1:26–38."),
        (55, "contrast", "Taken up, not crucified",
         "“I will take thee and raise thee to Myself.” The Arabic verb <em>mutawaffika</em> normally means to take a person in death, which is why some modern Muslims read this as a ordinary death followed by raising, while the majority hold that Jesus was raised without dying (see 4:157). Either way the Qur'an denies the crucifixion, which is the centre of the Christian gospel.",
         "Qur'an 3:55; 4:157–158; compare 1 Corinthians 15:3–5."),
        (67, "contrast", "Abraham was not a Jew",
         "The Qur'an insists Abraham was a <em>hanif</em>, a pure monotheist, neither Jew nor Christian, because he lived before the Torah and the Gospel. Paul makes a different argument from the same fact: Abraham was justified by faith before he was circumcised, and so is the father of all who believe. Both claim Abraham. They cannot both be right about what he proves.",
         "Qur'an 3:67; " + bible_link("romans", 4, "Romans 4") + "."),
        (199, "agreement", "Upright people among the People of the Scripture",
         "The Qur'an does not treat every Jew and Christian as an enemy. This verse praises those who believe in God, the Last Day, and do right. Muslims and Christians both have texts that honour the faithful of the other community, and both have texts that warn against unbelief. Fair reading means holding both.",
         "Qur'an 3:199; 5:82–83."),
    ],
    4: [
        (157, "contrast", "The crucifixion",
         "This is the single sharpest disagreement in this section. The Qur'an says, “They slew him not nor crucified him, but it appeared so unto them.” The Gospels say that Jesus was crucified under Pontius Pilate, that women found the tomb empty, and that the risen Jesus met his disciples. Islam's answer is that a substitute was crucified. Christianity's answer is that the crucifixion is the atonement.",
         "Qur'an 4:157–158; " + bible_link("luke", 24, "Luke 24") + "; 1 Corinthians 15:3–8."),
        (163, "context", "The Psalms to David",
         "The Qur'an lists the books God gave: the Psalms to David, the Torah to Moses, the Gospel to Jesus. In Islamic vocabulary, Zabur is the book of David, and the Psalms in the Bible are its nearest surviving form.",
         "Qur'an 4:163; 17:55; compare Psalm 23."),
        (171, "contrast", "Say not “Three”",
         "“Say not (unto Him): Three.” The Qur'an rejects the Trinity as a denial of God's unity, and it rejects the claim that the Messiah is God. A Christian must answer two things: that “three” is not three gods, and that the Son is not a second God beside the Father. If the Muslim's picture of the Trinity is three gods, the Christian agrees with the Qur'an's rejection.",
         "Qur'an 4:171; 5:73; compare " + bible_link("matthew", 28, "Matthew 28:19") + "."),
        (34, "context", "Household order",
         "This verse speaks of men as <em>qawwamun</em>, those who stand for and maintain women, and it has been read in very different ways. Pre-modern jurists read it as authority; many modern Muslims read it as responsibility and financial duty. The Arabic does not settle the modern argument by itself.",
         "Qur'an 4:34; compare 4:19; 4:11–12."),
    ],
    5: [
        (32, "agreement", "One life and all humanity",
         "“Whosoever killeth a human being ... it is as if he had killed all mankind.” The Qur'an states the value of a single life in the strongest terms, and it links the verse to the story of Cain and Abel. Jewish tradition has a similar saying in the Mishnah (Sanhedrin 4:5). Christians hold the same truth from Genesis 9:6, because the victim bears God's image.",
         "Qur'an 5:32; Genesis 9:6; Mishnah Sanhedrin 4:5."),
        (46, "context", "The Gospel in the Qur'an",
         "The Qur'an says it gave Jesus the Gospel, and that the Gospel contains guidance and light. Muslim scholars differ about whether the present four Gospels are the Injil. Some say yes, with corrections; others say the original Injil was lost. The Qur'an's own command in 5:47 is to judge by what God revealed in it, which is why the question matters.",
         "Qur'an 5:46–47; 3:3–4."),
        (72, "contrast", "“Allah is the Messiah”",
         "The Qur'an rejects the claim that God is the Messiah, and the claim that God is the third of three. Christians would also reject a plain reading of “God is the Messiah” as modalism, since the Father is not the Son. The real disagreement is whether the one God exists eternally as Father, Son and Spirit.",
         "Qur'an 5:72–73; compare " + bible_link("john", 10, "John 10:30–33") + "."),
        (90, "context", "Wine, gambling, idols",
         "The prohibition of intoxicants, gambling and divination is one of the clearest legal commands in the Qur'an. Muslim law treats it as a boundary of the community, and Muslim scholars give reasons of reason and purity. Christian readers will notice that the New Testament warns against drunkenness without making wine itself unlawful (Ephesians 5:18).",
         "Qur'an 5:90–91; Ephesians 5:18."),
        (116, "caution", "Mary in the Trinity?",
         "The Qur'an says God will ask Jesus whether he told people to take him and his mother as gods besides God. No Christian body worships Mary as divine; the Catholic and Orthodox honour her, and the creeds call her <em>Theotokos</em>, God-bearer. The Qur'an's picture here may reflect a popular practice or a particular group, not the Nicene faith. Say this plainly, without mocking the Qur'an.",
         "Qur'an 5:116; compare " + bible_link("luke", 1, "Luke 1:42") + "; the Nicene Creed."),
    ],
    6: [
        (101, "contrast", "A son without a consort",
         "The Qur'an argues that a son requires a consort, and God has none. The Christian doctrine answers that the Son is not begotten by a consort but is eternally begotten of the Father, and that the conception of Jesus was by the Spirit, not by a sexual act. The Qur'an's argument works against a pagan story, not against Nicaea. Say this carefully.",
         "Qur'an 6:101; " + bible_link("luke", 1, "Luke 1:34–35") + "."),
        (115, "contrast", "The words of God cannot be changed",
         "“None can change His words.” Muslims use this to defend the Qur'an's preservation; Christians use it of God's faithfulness. The disagreement is whether the earlier books we have are the books God gave. Christian answer: the manuscript evidence for the Bible is earlier and wider than the Qur'an's own text tradition, and no early Christian source reports a corrupted Bible.",
         "Qur'an 6:115; 6:34; 18:27."),
    ],
    7: [
        (54, "agreement", "Six days",
         "The Qur'an says God created the heavens and the earth in six days and then mounted the throne. The Bible also speaks of six days of work and a seventh of rest (Genesis 1:1–2:3). Both traditions have long argued about what “day” means here; neither text is a scientific timetable.",
         "Qur'an 7:54; 41:9–12; Genesis 1."),
    ],
    9: [
        (30, "caution", "Ezra, son of God?",
         "The Qur'an reports that some say Ezra is the son of God. No Jewish community today, and none in the classical sources, makes this claim. Some scholars see a reference to a small group, or to a charge remembered from controversy. Do not use this verse to say “Jews believe Ezra is God's son”. That would be a false claim about Judaism.",
         "Qur'an 9:30."),
        (31, "context", "Rabbis and monks as lords",
         "The Qur'an accuses some Jews and Christians of taking their scholars as lords besides God. Muslim tradition explains this as obedience to a human ruling against God's command, not as literal worship. The verse is a warning about religious authority, and it applies to Muslim scholars too.",
         "Qur'an 9:31; the report of Adi ibn Hatim in al-Tabari's commentary."),
    ],
    11: [
        (25, "context", "Noah and the pattern of prophecy",
         "The sura tells the same story many times: a messenger comes, the people mock him, the judgment falls, the faithful are saved. The Qur'an presents Muhammad as the last in that line, and it tells him to be patient because God's promise is true.",
         "Qur'an 11:25–49; 11:120."),
    ],
    12: [
        (3, "context", "The fairest of stories",
         "The Qur'an calls the story of Joseph the fairest of stories, and it tells it in one continuous arc rather than in scattered episodes. The biblical account in Genesis 37–50 is longer and includes details the Qur'an leaves out, such as Judah's speech and the genealogy. Both traditions read Joseph as a picture of innocent suffering rewarded.",
         "Qur'an 12:3; Genesis 37–50."),
    ],
    17: [
        (55, "context", "The Psalms given to David",
         "The Qur'an says God gave David the Psalms. This is the same book the Bible calls Psalms, and it is the strongest textual link between the Qur'an and the Hebrew Scriptures after the Torah.",
         "Qur'an 17:55; Psalm 23."),
        (70, "agreement", "The dignity of the children of Adam",
         "“We have honoured the children of Adam.” The Qur'an grounds human dignity in God's act, not in birth, tribe or wealth. Compare Genesis 1:27, where every person bears God's image. Both texts give a reason to treat the person across the table as a person, not a project.",
         "Qur'an 17:70; " + bible_link("genesis", 1, "Genesis 1:27") + "."),
        (111, "contrast", "No son",
         "The sura closes by denying that God has a son or a partner. This is a recurring Qur'anic argument, and it is the point at which the Christian confession of the Son is most directly rejected.",
         "Qur'an 17:111; 19:35; 25:2."),
    ],
    18: [
        (4, "contrast", "A warning about sons",
         "The sura opens by warning those who say God has taken a son. The Qur'an's concern is the honour of God's transcendence. A Christian answer must begin by agreeing that God is not a man and has no needs, and then show why the Son is not a creature added to God.",
         "Qur'an 18:4–5; compare John 1:1–3."),
        (9, "context", "The companions of the cave",
         "The story of the young men who slept in a cave is a Muslim retelling of the Christian legend of the Seven Sleepers of Ephesus. The Qur'an uses it to teach that God's timing is not ours, and it refuses to fix the number of sleepers.",
         "Qur'an 18:9–26."),
    ],
    19: [
        (16, "agreement", "Mary and the birth",
         "The Qur'an tells the birth of Jesus at length: the angel, the annunciation, Mary's question, the child speaking from the cradle. Compare " + bible_link("luke", 1, "Luke 1–2") + ", where the same announcement, the same question from Mary and the same miraculous conception appear, with different answers about who the child is. Islam and Christianity agree that the birth was a miracle. They disagree about the person.",
         "Qur'an 19:16–35; Luke 1:26–38."),
        (35, "contrast", "It befits not God to take a son",
         "“It befitteth not (the Majesty of) Allah that He should take unto Himself a son.” The Arabic verb <em>ittakhadha</em> means to take for oneself, and it carries the sense of acquisition. The Christian claim is not that God acquired a son but that the Son is eternally of the Father's own being. The disagreement is real, and it is about the word “begotten”.",
         "Qur'an 19:35; the Nicene Creed, “begotten, not made”."),
        (88, "contrast", "The heavens almost break",
         "The Qur'an describes the claim of a son as a cosmic offence: the heavens almost split, the earth almost opens. This is not a mild difference of opinion in the Qur'an's own frame. A Christian reader should feel the weight of that, and answer with the cross rather than with a slogan.",
         "Qur'an 19:88–92."),
    ],
    21: [
        (105, "context", "The Psalms and the inheritance of the earth",
         "“The earth will be inherited by My righteous slaves.” Muslim commentators identify this as a quotation from the Zabur, the Psalms. Compare " + B("psalms", 37, 11) + " The Qur'an knows and uses the Psalms.",
         "Qur'an 21:105; " + bible_link("psalms", 37, "Psalm 37") + "."),
        (26, "contrast", "A son again",
         "The sura again rejects the claim of a son, and calls the angels servants, not daughters of God. The Qur'an's polemic is aimed at Arabian paganism as much as at Christianity: the Meccans said the angels were God's daughters. Christians should not hear their own doctrine in that accusation.",
         "Qur'an 21:26–29; 53:19–20."),
    ],
    23: [
        (91, "contrast", "No son, no partner",
         "“Allah hath not chosen any son, nor is there any god along with Him.” The verse joins two denials. Christians deny the second with equal force. The question is whether the first is true.",
         "Qur'an 23:91; compare " + bible_link("john", 3, "John 3:16") + "."),
    ],
    24: [
        (35, "context", "The Light Verse",
         "The Light Verse is one of the most commented passages in Islam: a niche, a lamp, a glass like a star, oil from a blessed tree. Sunni and Sufi commentators read it as God's guidance in the heart. It is not a doctrine that God is a physical light.",
         "Qur'an 24:35; compare Psalm 27:1; John 8:12."),
        (31, "context", "Modesty",
         "This verse and 24:30 give the Qur'an's teaching on modest dress for women and men. Muslim lawyers differ about what must be covered and what the command means in practice; the disagreement is old and internal to Islam, not only between Muslims and outsiders.",
         "Qur'an 24:30–31; 33:59."),
    ],
    33: [
        (40, "contrast", "The seal of the prophets",
         "“Muhammad ... is the messenger of Allah and the seal of the prophets.” This is the Qur'an's clearest statement of finality, and it is the central obstacle to any later claim of revelation, including the Baháʼí claim. Christians, Jews and Muslims are not arguing about a detail here; they are arguing about whether the door of prophecy is shut.",
         "Qur'an 33:40; compare Hebrews 1:1–2."),
        (59, "context", "The outer garment",
         "The verse tells the Prophet's wives and the believing women to draw their outer garments around them. Muslim scholars differ widely about the form (headscarf, veil, cloak) and about whether the command is universal or addressed to a particular setting.",
         "Qur'an 33:59; 24:31."),
    ],
    36: [
        (78, "context", "The heart of the Qur'an",
         "Muslim tradition calls Yaseen the heart of the Qur'an. Its argument is the resurrection: the man who asks, who will give life to bones when they are dust? The answer is the God who made them the first time.",
         "Qur'an 36:78–79; the title is from a hadith in al-Tirmidhi."),
    ],
    43: [
        (59, "contrast", "A servant, not a son",
         "“He was no more than a servant whom We showed favour.” The Qur'an honours Jesus and refuses to call him Son. The Christian answer is that servant and Son are not rivals: Philippians 2 calls the Son a servant precisely because he is the Son.",
         "Qur'an 43:59; " + bible_link("philippians", 2, "Philippians 2:5–11") + "."),
    ],
    48: [
        (29, "context", "The believers in the Gospel",
         "The sura says the believers are described in the Torah and the Gospel. Muslim commentators take this as a reference to the Bible's descriptions of a faithful community. It is one of several Qur'anic verses that treat the earlier Scriptures as still readable and true in substance.",
         "Qur'an 48:29; Deuteronomy 18:18; Mark 4:26–29."),
    ],
    49: [
        (13, "agreement", "Nations and tribes",
         "“We ... made you nations and tribes, that ye may know each other.” The Qur'an grounds human equality in creation and makes difference a reason for knowledge, not contempt. This is the verse to remember when a conversation about religion starts to become a conversation about peoples.",
         "Qur'an 49:13; compare Acts 17:26."),
    ],
    53: [
        (19, "context", "The three goddesses",
         "The sura names al-Lat, al-Uzza and Manat, the three goddesses of Mecca, and denies their power. Early Muslim historians report an episode in which the Prophet first spoke favourably of them and then withdrew the words; most scholars reject that report as unsound. Mention it only as a disputed report, not as Qur'anic text.",
         "Qur'an 53:19–23; the report is in al-Tabari and Ibn Sa'd."),
        (36, "context", "The scrolls of Moses and Abraham",
         "The Qur'an asks whether the hearer has news of the books of Moses and of Abraham, “who paid his debt”. These are the <em>suhuf</em>, the scrolls, which the Qur'an treats as earlier revelation now largely lost. See the page on the scrolls in this section.",
         "Qur'an 53:36–37; 87:18–19."),
    ],
    55: [
        (14, "agreement", "Man from clay",
         "The Qur'an says God created man from clay like pottery, and the jinn from fire. Genesis says God formed man from the dust of the ground and breathed life into him. Both traditions teach that the human being is made, not self-made, and that life is a gift.",
         "Qur'an 55:14–15; " + bible_link("genesis", 2, "Genesis 2:7") + "."),
    ],
    61: [
        (6, "contrast", "Ahmad",
         "The Qur'an quotes Jesus announcing a messenger after him named Ahmad, a name close to Muhammad. Christian readers point out that the Gospel of John promises the Spirit, the Comforter, not a prophet named Ahmad (John 14:16, 26; 16:7). Muslims read those promises as referring to Muhammad. This is a real and important disagreement about one text.",
         "Qur'an 61:6; " + bible_link("john", 14, "John 14:16, 26") + "."),
        (14, "context", "The helpers of God",
         "The sura praises those who became “helpers of Allah”, the disciples of Jesus. The Qur'an honours the first followers of Jesus, even while it denies his crucifixion. This is a useful place to start a conversation: both faiths honour the disciples, and both claim to follow the one God of Abraham.",
         "Qur'an 61:14; 3:52; 5:111."),
    ],
    67: [
        (1, "context", "The Dominion",
         "The sura opens with blessing on the One in whose hand is the dominion, who created death and life to test which of us is best in deeds. It is short, rhythmic and often memorised whole.",
         "Qur'an 67:1–2."),
    ],
    75: [
        (3, "context", "The bones",
         "The sura answers the one who asks whether God can gather scattered bones. It says yes, and it adds that God can restore even the fingertips — a detail Muslim commentators note as a sign of the resurrection of the body, not merely of a soul.",
         "Qur'an 75:1–4; compare Ezekiel 37:1–14."),
    ],
    87: [
        (18, "context", "The scrolls of Abraham and Moses",
         "The Qur'an says this teaching is in the former scrolls, the scrolls of Abraham and Moses. Islam therefore claims continuity with a written revelation older than the Qur'an, and it treats the loss of those scrolls as a loss.",
         "Qur'an 87:18–19; see the page on the scrolls."),
    ],
    96: [
        (1, "context", "Read",
         "By Muslim tradition this is the first revelation, received in the cave of Hira when the Prophet was about forty. The first word is a command to read, and the passage honours the pen and what people write.",
         "Qur'an 96:1–5; the report is in Bukhari and Muslim."),
    ],
    98: [
        (1, "context", "The clear proof",
         "The sura is named for the clear proof, understood as the Prophet himself. It divides the People of the Scripture into those who accept the proof and those who turn away, and it describes the upright as those who pray, give alms and fear God.",
         "Qur'an 98:1–8."),
    ],
    109: [
        (6, "context", "Unto you your religion",
         "The last verse is often quoted as a charter of tolerance. In its own setting it is a refusal of compromise: the Meccans proposed that each side worship the other's gods in turn, and the sura refuses. It draws a boundary; it does not say that all beliefs are equally true.",
         "Qur'an 109:1–6."),
    ],
    112: [
        (1, "contrast", "The unity of God",
         "The sura is the Qur'an's shortest creed: God is one, self-sufficient, unborn and unbegotten, without equal. Christians agree with the first line and with the denial of any partner. The disagreement is whether the one God is Father, Son and Spirit, or a single person. Notice that the sura does not mention the Trinity; it rejects partners and offspring.",
         "Qur'an 112:1–4; " + bible_link("deuteronomy", 6, "Deuteronomy 6:4") + "."),
    ],
    113: [
        (1, "context", "The suras of refuge",
         "This sura and the next are the <em>mu'awwidhatayn</em>, the two suras of refuge, recited for protection from harm and from the evil eye. They are the last two pages of the Qur'an and are said before sleep and in times of fear.",
         "Qur'an 113; 114."),
    ],
    114: [
        (1, "context", "The whisperer",
         "The last sura asks refuge from the whisperer who withdraws, who whispers into the hearts of people, from among jinn and humankind. Islam's doctrine of evil includes both a spiritual tempter and human persuasion, and this verse names both.",
         "Qur'an 114:1–6."),
    ],
}

# ── Theme detection for the suras without a curated introduction ──────────
TOPICS = [
    (("Abraham",), "the story of Abraham"),
    (("Moses", "Pharaoh"), "Moses and Pharaoh"),
    (("Noah",), "Noah and the flood"),
    (("Jesus", "Mary"), "Jesus and Mary"),
    (("Solomon", "David"), "David and Solomon"),
    (("Joseph",), "the story of Joseph"),
    (("the Hour", "Resurrection"), "the Day of Resurrection"),
    (("Gardens", "Paradise"), "the gardens of Paradise"),
    (("Fire", "Hell"), "the fire of judgment"),
    (("angels",), "the angels"),
    (("idols", "partners"), "the idols of Mecca"),
    (("hypocrites",), "the hypocrites"),
    (("Scripture",), "the People of the Scripture"),
    (("prayer",), "prayer"),
    (("alms", "charity", "spend"), "giving alms"),
    (("fasting",), "fasting"),
    (("fight", "war", "battle"), "war and peace"),
    (("orphans", "inheritance"), "family and inheritance"),
    (("patience",), "patience in hardship"),
    (("signs",), "the signs of God in creation"),
]


def derived_intro(chapter, text):
    found = []
    lower = text.lower()
    for needles, phrase in TOPICS:
        if phrase in found:
            continue
        if any(n.lower() in lower for n in needles):
            found.append(phrase)
    kind = "Meccan" if chapter["type"] == "meccan" else "Medinan"
    sentence = (f"{chapter['transliteration']} ({chapter['translation']}) is a {kind} sura "
                f"of {chapter['total_verses']} verses. ")
    if found:
        top = found[:3]
        if len(top) == 1:
            sentence += f"It gives attention to {top[0]}."
        elif len(top) == 2:
            sentence += f"It gives attention to {top[0]} and {top[1]}."
        else:
            sentence += f"It gives attention to {top[0]}, {top[1]} and {top[2]}."
    sentence += (" Muslim tradition places it " +
                 ("among the Meccan suras, from the years before the community moved to Medina."
                  if kind == "Meccan" else
                  "among the Medinan suras, from the years of the community in Medina."))
    return sentence


def auto_note(chapter, text):
    """One honest reading note for a sura with no curated notes."""
    intro = derived_intro(chapter, text)
    return [(1, "context", "Reading note",
             esc(intro) + " Read a sura as a whole and in order. A single verse lifted out of a long sura can be made to say almost anything.",
             "Qur'an " + str(chapter["id"]) + "; see the introduction above.")]


def page(chapter, sura, prev_id, next_id):
    sid = chapter["id"]
    fname = f"sura-{sid:03d}.html"
    title = f"Sura {sid}. {chapter['transliteration']} — {chapter['translation']} | Qur'an Rooted"
    desc = (f"Read Sura {sid}, {chapter['transliteration']} ({chapter['translation']}), "
            f"{chapter['total_verses']} verses, in the Pickthall translation, with notes.")
    kind = "Meccan" if chapter["type"] == "meccan" else "Medinan"
    body = chapter["transliteration"] + "".join(v["translation"] for v in sura["verses"])

    notes = NOTES.get(sid) or auto_note(chapter, body)
    intro = INTROS.get(sid) or derived_intro(chapter, body)

    parts = [HEAD.format(title=esc(title), desc=esc(desc), file=fname,
                         quran_here="", crumb_tail="<span>&rsaquo;</span><strong>Sura " + str(sid) + "</strong>")]
    parts.append('  <main>\n')
    parts.append(f'    <h1>Sura {sid}. {esc(chapter["transliteration"])}</h1>\n')
    parts.append(f'    <p class="lede">{esc(chapter["translation"])} · {kind} · {chapter["total_verses"]} verses</p>\n')
    parts.append(f'    <p class="meta">Translated by {TRANSLATOR} ({YEAR}). The Qur\'an is the Arabic text; '
                 f'this is a translation and is not recited as Scripture.</p>\n')
    parts.append(f'    <p>{esc(intro)}</p>\n')
    parts.append(f'    <div class="verse-block" aria-label="Sura {sid}">\n')

    # group notes by verse
    by_verse = {}
    for (v, kind_note, heading, text, cite) in notes:
        by_verse.setdefault(v, []).append((kind_note, heading, text, cite))
    counter = 0
    marker_for = {}
    for verse in sura["verses"]:
        num = verse["id"]
        markers = ""
        for n in by_verse.get(num, []):
            counter += 1
            marker_for[counter] = n
            markers += (f'<button class="fn" data-note="n{sid}-{counter}" '
                        f'aria-label="Footnote {counter}">{counter}</button>')
        parts.append(f'      <div class="v"><span class="num">{num}</span>'
                     f'<span class="t">{esc(verse["translation"].strip())}{markers}</span></div>\n')
    parts.append('    </div>\n')

    if marker_for:
        parts.append('    <section class="notes">\n      <h3>Notes</h3>\n      <ol class="note-list">\n')
        for idx in sorted(marker_for):
            kind_note, heading, text, cite = marker_for[idx]
            parts.append(f'        <li class="note" id="note-n{sid}-{idx}" data-kind="{kind_note}">\n'
                         f'          <span class="note-tag">{esc(heading)}</span>\n'
                         f'          <p>{text}</p>\n'
                         f'          <p class="cite">{cite}</p>\n'
                         f'        </li>\n')
        parts.append('      </ol>\n    </section>\n')

    prev_link = (f'<a href="sura-{prev_id:03d}.html">← Sura {prev_id}</a>' if prev_id
                 else '<a href="quran.html">← Qur\'an index</a>')
    next_link = (f'<a href="sura-{next_id:03d}.html">Sura {next_id} →</a>' if next_id
                 else '<a href="quran.html">Qur\'an index →</a>')
    parts.append(f'    <div class="pager">\n      {prev_link}\n      <a href="quran.html">All 114 suras</a>\n      {next_link}\n    </div>\n')
    parts.append('  </main>\n\n')
    parts.append(FOOT)
    return fname, "".join(parts)


def index_page(chapters, verses_by_sura):
    total = sum(c["total_verses"] for c in chapters)
    rows = []
    for c in chapters:
        kind = "Meccan" if c["type"] == "meccan" else "Medinan"
        rows.append(
            f'          <tr><td class="ref-col"><a href="sura-{c["id"]:03d}.html">{c["id"]}</a></td>'
            f'<td>{esc(c["transliteration"])}</td><td>{esc(c["translation"])}</td>'
            f'<td class="ref-col">{kind}</td><td class="ref-col">{c["total_verses"]}</td></tr>')
    table = "\n".join(rows)
    title = "The Qur'an — 114 Suras with Notes | Qur'an Rooted"
    desc = ("Read all 114 suras of the Qur'an in the public-domain Pickthall translation, "
            "with introductions, notes and a plain account of how Muslims read the book.")
    return HEAD.format(title=esc(title), desc=esc(desc), file="quran.html", quran_here=' class="here"', crumb_tail="") + f"""  <main>
    <h1>The Qur'an</h1>
    <p class="lede">For Muslims the Qur'an is the speech of God, sent down to Muhammad in Arabic. This section gives the whole book in a public-domain English translation, with notes that explain what the text says and where it meets the Bible.</p>

    <div class="callout plain">
      <h4>What this is, and what it is not</h4>
      <p>The Arabic Qur'an is the Scripture. No translation is. Pickthall's English is a careful rendering from the 1930s, in a slightly old style, and it is in the public domain. Use it to learn what the book contains and to quote it fairly. Do not use it to replace the Arabic in recitation or prayer.</p>
    </div>

    <div class="hero-stats">
      <div class="stat"><strong>114</strong><span>Suras</span></div>
      <div class="stat"><strong>{total:,}</strong><span>Verses</span></div>
      <div class="stat"><strong>86</strong><span>Meccan suras</span></div>
      <div class="stat"><strong>28</strong><span>Medinan suras</span></div>
    </div>

    <h2>What the Qur'an is</h2>
    <p>Muslims call the Qur'an <em>kalam Allah</em>, the speech of God. It was not written by Muhammad, in the Muslim account, but spoken through him over about twenty-two years. The first revelation came in a cave near Mecca, by tradition around 610 CE, when he was about forty. The last came shortly before his death in 632. The book has 114 suras, arranged roughly from the longest to the shortest, not in the order of revelation.</p>
    <p>Each sura has a name, and most open with the <em>basmala</em>, the phrase “In the name of Allah, the Beneficent, the Merciful”. Muslims divide the suras into those revealed before the move to Medina (Meccan) and those revealed after it (Medinan). The Meccan suras are short, urgent and focused on God, judgment and the resurrection. The Medinan suras are long and legal, because they address a community with a government.</p>

    <h2>How the text came together</h2>
    <p>Muslim tradition says the revelations were memorised and written on whatever was at hand during the Prophet's life. Under the first caliph, Abu Bakr, a collection was made. Under the third caliph, Uthman, around 650 CE, one written text was standardised and copies were sent to the main cities. Muslims believe this text is preserved without change; the manuscripts of the first centuries support a stable consonantal text, with early differences in spelling and reading.</p>
    <p>The Qur'an is not the only Muslim authority. The <em>sunna</em>, the example of the Prophet recorded in hadith collections, explains and fills out the Qur'an, and Islamic law draws on both. But the Qur'an is the highest text, and no hadith can set it aside.</p>

    <h2>The translation used here</h2>
    <p>Marmaduke Pickthall, <em>The Meaning of the Glorious Koran</em> (1930). Pickthall was an English Muslim, and his aim was a literal, dignified English. The work is in the public domain in the United States and in life-plus-seventy countries: the translator died in 1936, so copyright ended in 2007 in those countries and on 1 January 2026 in the United States. The text was downloaded from the quran-json project, which records that licence.</p>
    <p>Pickthall's English is old-fashioned in places (“Allah” rather than “God”; “thee”; “doth”). Keep that in mind when you quote him. The notes on each sura are written for this site, not by Pickthall, and they say where they differ from his rendering.</p>

    <div class="callout warn">
      <h4>How to read it fairly</h4>
      <p>Read a sura whole before you judge a verse. Learn the occasion of a verse if the tradition gives one. Do not lift a fragment out of a long argument, and do not quote a translation as if the Arabic were being quoted. The same rules you would want a Muslim to use with the Bible apply to the Qur'an.</p>
    </div>

    <h2>All 114 suras</h2>
    <p>Each sura page has the full text, a short introduction, and notes where a verse needs context or where it speaks directly to Christian teaching.</p>
    <div class="table-wrap">
      <table>
        <thead><tr><th>No.</th><th>Name</th><th>Meaning</th><th>Revealed</th><th>Verses</th></tr></thead>
        <tbody>
{table}
        </tbody>
      </table>
    </div>

    <h2>Where the Qur'an meets the Bible</h2>
    <p>The Qur'an names four earlier books: the Tawrat given to Moses, the Zabur given to David, the Injil given to Jesus, and the scrolls of Abraham and Moses. It honours Jesus, affirms his virgin birth, and calls him the Messiah. It denies that he was crucified, that he is the Son of God, and that God is three. The other pages in this section take each of those claims one at a time, beside the biblical text.</p>
    <div class="grid">
      <a class="card" href="tawrat.html"><span class="step">Torah</span><h3>The Tawrat</h3><p>What the Qur'an says about the Torah, and what happened to it.</p></a>
      <a class="card" href="zabur.html"><span class="step">Psalms</span><h3>The Zabur</h3><p>The book of David, and the Psalms we have.</p></a>
      <a class="card" href="injil.html"><span class="step">Gospel</span><h3>The Injil</h3><p>The Gospel given to Jesus, and the four Gospels.</p></a>
      <a class="card" href="suhuf.html"><span class="step">Scrolls</span><h3>The Scrolls</h3><p>The scrolls of Abraham and Moses.</p></a>
    </div>

    <div class="sources">
      <h3>Sources</h3>
      <ul>
        <li>Marmaduke Pickthall, <em>The Meaning of the Glorious Koran</em> (1930), public domain. Data copy: <a href="https://quran-json.risanb.com/translations/en-pickthall/quran.json">quran-json.risanb.com</a>.</li>
        <li>Chapter names, revelation place and verse counts: Tanzil.net, CC BY 3.0, via the same project.</li>
        <li>Qur'an quotations in the notes are Pickthall's unless stated otherwise.</li>
      </ul>
    </div>

    <div class="pager">
      <a href="index.html">← Islam Rooted</a>
      <a href="sura-001.html">Start with Sura 1 →</a>
    </div>
  </main>

""" + FOOT


def main():
    with open(os.path.join(DATA, "chapters.json"), encoding="utf-8") as fh:
        chapters = json.load(fh)
    with open(os.path.join(DATA, "pickthall.json"), encoding="utf-8") as fh:
        suras = json.load(fh)
    if len(chapters) != 114 or len(suras) != 114:
        raise SystemExit("expected 114 suras")
    total = sum(len(s["verses"]) for s in suras)
    if total != 6236:
        raise SystemExit(f"expected 6236 verses, found {total}")
    for c, s in zip(chapters, suras):
        if c["id"] != s["id"] or c["total_verses"] != len(s["verses"]):
            raise SystemExit(f"sura {c['id']} count mismatch")

    for i in range(114):
        prev_id = i if i > 0 else None
        next_id = i + 2 if i < 113 else None
        fname, html_text = page(chapters[i], suras[i], prev_id, next_id)
        with open(os.path.join(OUT, fname), "w", encoding="utf-8") as fh:
            fh.write(html_text)
    with open(os.path.join(OUT, "quran.html"), "w", encoding="utf-8") as fh:
        fh.write(index_page(chapters, suras))
    print(f"wrote 114 sura pages and quran.html ({total} verses)")


if __name__ == "__main__":
    main()
