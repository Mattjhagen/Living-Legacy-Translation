#!/usr/bin/env python3
"""Parse the public-domain 1830 Book of Mormon (Project Gutenberg eBook #17)
and rebuild the fifteen book pages in lds/.

Source: https://www.gutenberg.org/cache/epub/17/pg17.txt
Project Gutenberg eBook #17, "The Book of Mormon", public domain in the US.
The text is the 1830 first edition, so spelling, capitalisation and
punctuation are the 1830 forms.

Run:  python3 scripts/build_bom.py
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "bom", "book_of_mormon_1830.txt")
OUT = os.path.join(ROOT, "lds")
LLT = os.path.join(ROOT, "json", "llt")
BOOKS_INDEX = os.path.join(ROOT, "json", "books_index.json")

BOOKS = [
    {
        "slug": "1-nephi", "name": "1 Nephi",
        "heading": "THE FIRST BOOK OF NEPHI HIS REIGN AND MINISTRY (1 Nephi)",
        "chapters": 22, "title": "First Nephi",
        "intro": (
            "First Nephi opens in Jerusalem in the first year of Zedekiah, around 600 BC. "
            "Lehi, a prophet, is warned to leave the city with his family. His son Nephi "
            "writes the account: the journey into the wilderness, the return for the brass "
            "plates, the vision of the tree, the building of a ship, and the crossing to a "
            "promised land. The book presents itself as Nephi's own record, written on plates "
            "and kept by his descendants."
        ),
        "angle": (
            "The book's own claim is that God guided a family out of Jerusalem and that the "
            "same covenant story continued in another land. Read beside the Bible, chapter 3 "
            "sounds like Abraham's obedience, chapter 8 like Ezekiel's visions, and chapter 13 "
            "like a retelling of the church's history from a distance."
        ),
        "use": (
            "First Nephi is where most readers start, and where LDS missionaries usually begin. "
            "It is read in Sunday School and in personal study, and the account of the tree of "
            "life is one of the most quoted passages in LDS teaching. The missionary invitation "
            "is to read it and pray about it (Moroni 10:4-5)."
        ),
    },
    {
        "slug": "2-nephi", "name": "2 Nephi",
        "heading": "THE SECOND BOOK OF NEPHI",
        "chapters": 33, "title": "Second Nephi",
        "intro": (
            "Second Nephi carries the family story forward. Lehi blesses his sons and dies; "
            "Nephi leads a separate community; the record passes to his brother Jacob. Large "
            "stretches quote Isaiah, and chapter 31 sets out what the book calls the doctrine "
            "of Christ: faith, repentance, baptism, the gift of the Holy Ghost, and enduring to "
            "the end."
        ),
        "angle": (
            "This is the most theological book in the Book of Mormon. Chapter 2 argues about "
            "freedom and the fall; chapter 9 preaches redemption; chapter 25 explains why the "
            "book quotes Isaiah; chapter 31 gives the clearest summary of salvation in the "
            "whole volume. A Christian will recognise much of the vocabulary and will notice "
            "where the emphasis falls differently."
        ),
        "use": (
            "Second Nephi is the usual source for LDS teaching on the fall, agency and the "
            "doctrine of Christ. 2 Nephi 25:23 and 2 Nephi 2:25 are among the most quoted "
            "verses in the LDS canon, in lessons and on the mission field."
        ),
    },
    {
        "slug": "jacob", "name": "Jacob",
        "heading": "THE BOOK OF JACOB",
        "chapters": 7, "title": "Jacob",
        "intro": (
            "Jacob, Nephi's younger brother, keeps the record after him. He preaches in the "
            "temple against pride and against the love of riches, quotes Zenos on the olive "
            "tree, and argues with a man named Sherem who denies Christ. The book is short and "
            "direct: a sermon, a parable, and a controversy."
        ),
        "angle": (
            "The allegory of the olive tree in chapters 5 and 6 is the longest sustained "
            "parable in the Book of Mormon, and it works like the parables of the prophets: a "
            "vineyard, a disappointed owner, grafts, and a final harvest. Chapter 4 quotes "
            "Zenos and Zenock, two prophets named in the Book of Mormon but not in the Bible."
        ),
        "use": (
            "Jacob 4-6 is read as a warning against pride and as a picture of God's patience "
            "with a covenant people. Jacob 2:18-19 on riches and the one thing needful is "
            "often quoted in LDS lessons about generosity."
        ),
    },
    {
        "slug": "enos", "name": "Enos",
        "heading": "THE BOOK OF ENOS",
        "chapters": 1, "title": "Enos",
        "intro": (
            "One chapter, twenty-seven verses, and one of the most personal passages in the "
            "Book of Mormon. Enos, a grandson of Lehi, goes hunting, remembers his father's "
            "teaching, and prays through the day and into the night until he receives a "
            "witness that his sins are forgiven. He then prays for his people and for his "
            "enemies."
        ),
        "angle": (
            "The book is about prayer and assurance. Enos asks how forgiveness happens and is "
            "told that it is because of faith in Christ. A Christian reader will hear the "
            "language of justification and adoption, and will also notice the LDS emphasis on "
            "praying for the record and for one's enemies."
        ),
        "use": (
            "Enos is a favourite text in LDS teaching on prayer and on receiving a testimony. "
            "The phrase 'the wrestle which I had before God' (Enos 1:2) is widely used for "
            "spiritual struggle."
        ),
    },
    {
        "slug": "jarom", "name": "Jarom",
        "heading": "THE BOOK OF JAROM",
        "chapters": 1, "title": "Jarom",
        "intro": (
            "Fifteen verses covering about sixty years. Jarom, a son of Enos, writes briefly: "
            "the people keep the law of Moses, the prophets warn them, and the record "
            "continues. He says plainly that he writes little because the plates are small and "
            "the readers will need the space."
        ),
        "angle": (
            "The book is a hinge in the record, not a sermon. It shows the community living "
            "under the law of Moses while expecting Christ, which is the Book of Mormon's "
            "standard picture of pre-Christian Israel."
        ),
        "use": (
            "Jarom is read mainly as history and as a link between Enos and Omni. Its value is "
            "the plain statement that the record was kept for a future reader."
        ),
    },
    {
        "slug": "omni", "name": "Omni",
        "heading": "THE BOOK OF OMNI",
        "chapters": 1, "title": "Omni",
        "intro": (
            "Five keepers of the record write in turn, most of them in a few sentences. Omni, "
            "Amaron, Chemish, Abinadom and Amaleki pass the plates along. In Amaleki's part the "
            "people of Zarahemla are discovered, the Mulekites, and the record moves toward the "
            "reign of King Benjamin."
        ),
        "angle": (
            "This is the Book of Mormon's equivalent of a genealogical footnote, and it is "
            "honest about its own thinness. It also introduces the Mulekites, a group the book "
            "says left Jerusalem at the time of Zedekiah."
        ),
        "use": (
            "Omni is read for the Mulekite story and for the transition to Mosiah. Amaleki's "
            "closing exhortation to offer one's whole soul as an offering to Christ (Omni "
            "1:26) is often quoted."
        ),
    },
    {
        "slug": "words-of-mormon", "name": "Words of Mormon",
        "heading": "THE WORDS OF MORMON",
        "chapters": 1, "title": "Words of Mormon",
        "intro": (
            "A short bridge, eighteen verses long, in which Mormon explains how he made the "
            "record: he abridged the larger plates and then found the small plates of Nephi "
            "and attached them. This chapter is the key to the book's own account of its "
            "structure."
        ),
        "angle": (
            "Chapter 1 is the editorial note: it says why the book has two lines of records "
            "and why both were kept. Read as evidence, it explains the seams a reader will "
            "notice between the small and large plates."
        ),
        "use": (
            "Words of Mormon is usually read as an introduction to the book's composition and "
            "as a statement of Mormon's purpose: to persuade people to come to Christ."
        ),
    },
    {
        "slug": "mosiah", "name": "Mosiah",
        "heading": "THE BOOK OF MOSIAH",
        "chapters": 29, "title": "Mosiah",
        "intro": (
            "King Benjamin gathers his people and preaches the sermon the book is famous for: "
            "the angel's announcement of Christ's birth, the natural man, and service. Then "
            "come the people of Zeniff, the preaching of Abinadi, the conversion of Alma, and "
            "the shift from kings to judges."
        ),
        "angle": (
            "Mosiah contains the clearest atonement teaching in the Book of Mormon and the "
            "clearest birth announcement (3:8). It also tells the story of Abinadi, burned for "
            "quoting Isaiah 52-53. Chapter 14 quotes Isaiah 53 at length, which makes Mosiah "
            "an important book for comparing the two canons."
        ),
        "use": (
            "Mosiah 2-5 is standard LDS reading for the sacrament and for covenant renewal. "
            "Mosiah 3:19 (the natural man) and Mosiah 18:8-10 (the baptismal covenant) are among "
            "the most quoted passages in LDS teaching."
        ),
    },
    {
        "slug": "alma", "name": "Alma",
        "heading": "THE BOOK OF ALMA",
        "chapters": 63, "title": "Alma",
        "intro": (
            "The longest book in the Book of Mormon. Alma the Younger is stopped by an angel, "
            "repents, and becomes the chief judge and high priest. The book follows his "
            "missionary journeys, the sons of Mosiah among the Lamanites, the war chapters, "
            "and the preaching of faith, repentance and the resurrection in chapters 32-42."
        ),
        "angle": (
            "Alma is where the Book of Mormon does its most sustained theology: the seed and "
            "the word (32), the justice of God (42), the resurrection (40-41), and the "
            "conversion of the anti-Christ Korihor (30). It also contains the book's most "
            "detailed war narrative."
        ),
        "use": (
            "Alma 32 (faith as a seed) and Alma 42 (justice, mercy and the atonement) are "
            "central in LDS lessons. Alma 7:10-12 is used as a prophecy of Christ's birth, and "
            "Alma 34:8-14 as a sermon on the atonement."
        ),
    },
    {
        "slug": "helaman", "name": "Helaman",
        "heading": "THE BOOK OF HELAMAN",
        "chapters": 16, "title": "Helaman",
        "intro": (
            "The record passes to Helaman, grandson of Alma, and then to his sons Nephi and "
            "Lehi. The book covers war with the Lamanites, the ministry of Nephi and Lehi (chapter "
            "5), the judgments of God (chapter 12), and the signs given at the birth and death of "
            "Christ (chapters 14-15). It ends with the rise of the Gadianton robbers."
        ),
        "angle": (
            "Helaman alternates between war and revival. Chapter 5 (the prison and the fire) "
            "and chapter 12 (the voice of the Lord to Nephi) are the theological high points; "
            "chapter 14 names the signs that will mark Christ's birth and death."
        ),
        "use": (
            "Helaman 5:12 (the rock of our Redeemer) is one of the best-known verses in the LDS "
            "canon, and Helaman 14 is read for the signs of Christ's birth and death. The two "
            "thousand young warriors usually called the sons of Helaman appear earlier, in Alma "
            "53 and 56-58, not in this book."
        ),
    },
    {
        "slug": "3-nephi", "name": "3 Nephi",
        "heading": "THIRD BOOK OF NEPHI",
        "chapters": 30, "title": "Third Nephi",
        "intro": (
            "The heart of the Book of Mormon. After signs and the destruction of cities, the "
            "risen Christ appears to a gathered people in the land Bountiful. He shows his "
            "wounds, teaches a sermon close to the Sermon on the Mount, chooses twelve "
            "disciples, institutes the sacrament, and prays for the people. Chapters 11-28 "
            "carry most of the book's weight."
        ),
        "angle": (
            "This is the book's central claim: that the resurrected Jesus visited the "
            "Americas. Large parts of chapters 12-14 repeat Matthew 5-7, and chapter 11 "
            "repeats the baptismal formula. The comparison with the Bible is direct and "
            "unusually close, which is why this book matters in any serious conversation about "
            "the Book of Mormon."
        ),
        "use": (
            "3 Nephi 11 is the standard reading for LDS teaching on the Godhead and on baptism. "
            "3 Nephi 18 is used for the sacrament, and 3 Nephi 27 for the name of the church."
        ),
    },
    {
        "slug": "4-nephi", "name": "4 Nephi",
        "heading": "FOURTH NEPHI",
        "chapters": 1, "title": "Fourth Nephi",
        "intro": (
            "One chapter, forty-nine verses, covering almost two hundred years. After Christ's "
            "visit the people live in peace and share their goods; then pride returns, "
            "divisions appear, and the book ends with the people splitting into Nephites and "
            "Lamanites again."
        ),
        "angle": (
            "This is the Book of Mormon's picture of a society after a visitation of Christ. "
            "It reads like a summary of Acts 2-5 extended over centuries, and its descent into "
            "division is the book's recurring warning."
        ),
        "use": (
            "4 Nephi 1:15-18, the account of a people with all things in common, is often used "
            "in LDS teaching about unity and consecration."
        ),
    },
    {
        "slug": "mormon", "name": "Mormon",
        "heading": "THE BOOK OF MORMON",
        "chapters": 9, "title": "Mormon",
        "intro": (
            "Mormon's own record. He writes as a general and a prophet during the final wars "
            "of his people, describes their destruction, and speaks directly to readers in his "
            "own day and in the last days. Chapter 9 is his last testimony to unbelief, "
            "miracles and the judgment of God."
        ),
        "angle": (
            "The book is lament and warning. Mormon 6 describes the last battle. Chapter 7 is "
            "his sermon to the remnant; chapters 8-9 are Moroni's first farewell. It is the "
            "darkest book in the volume and the most personal."
        ),
        "use": (
            "Mormon 8-9 is read for its warnings about unbelief, and Mormon 9:9 on the "
            "unchanging God is a favourite text. Moroni's promise to readers comes later, in "
            "Moroni 10."
        ),
    },
    {
        "slug": "ether", "name": "Ether",
        "heading": "THE BOOK OF ETHER",
        "chapters": 15, "title": "Ether",
        "intro": (
            "The record of the Jaredites, a people whose story begins at the tower of Babel and "
            "travels to "
            "the promised land. Moroni abridges their history: prophets, kings, secret "
            "combinations, war, and a final destruction. Chapter 12 is the book's great "
            "chapter on faith, hope and charity."
        ),
        "angle": (
            "Ether is the Book of Mormon's oldest story and its most tragic. It also contains "
            "the clearest statement of faith as evidence of things not seen, which invites "
            "direct comparison with Hebrews 11."
        ),
        "use": (
            "Ether 12:6 (faith and evidence) and Ether 12:27 (weakness and grace) are among "
            "the most quoted verses in the LDS canon."
        ),
    },
    {
        "slug": "moroni", "name": "Moroni",
        "heading": "THE BOOK OF MORONI",
        "chapters": 10, "title": "Moroni",
        "intro": (
            "Moroni finishes his father's record. He explains baptism and the sacrament, "
            "records his father's sermon on faith, hope and charity (chapter 7), condemns the "
            "baptism of infants, and closes with an invitation to read the book and ask God "
            "whether it is true (10:4-5). Chapter 10 ends with the promise of spiritual gifts."
        ),
        "angle": (
            "Moroni 7 is a sermon on charity that leans heavily on 1 Corinthians 13, and "
            "Moroni 10 is the book's altar call. The closing verses are the most evangelistic "
            "in the Book of Mormon and the ones most often quoted to inquirers."
        ),
        "use": (
            "Moroni 10:4-5 is the standard LDS invitation to every investigator: read, "
            "remember God's mercy, and ask him in faith whether the book is true. It is the "
            "most quoted passage in LDS missionary work."
        ),
    },
]

# Bible passages loaded from the Living Legacy Translation.
# Each note: anchor (chapter, verse), id, kind, tag, body.
NOTES = {
    "1-nephi": [
        {"anchor": (3, 7), "id": "faithful", "kind": "agreement", "tag": "Agreement",
         "body": "The verse most often memorised from this book. Nephi says he will go and do "
                 "what the Lord commands, because the Lord does not give a commandment without "
                 "preparing a way. The confidence is the same confidence the Bible asks for, "
                 "though the Bible grounds it in God's character rather than in a promise about "
                 "every command.",
         "bible": [("philippians", 4, 13, 13)]},
        {"anchor": (8, 10), "id": "tree", "kind": "context", "tag": "Context",
         "body": "The vision of the tree of life is the book's first great symbolic passage: a "
                 "tree, fruit, a rod of iron, a mist of darkness, and a great and spacious "
                 "building. LDS readers treat it as an allegory of the love of God, the word of "
                 "God, and the pride that pulls people away. It echoes the garden and the "
                 "prophets' vineyard imagery without quoting them.",
         "bible": [("psalms", 1, 3, 3)]},
        {"anchor": (13, 40), "id": "plain", "kind": "contrast", "tag": "Contrast",
         "body": "Nephi says the record will make plain the covenants of the Lord and that "
                 "many plain and precious things have been taken from the book of the Lamb. "
                 "Protestants answer with the Bible's own warnings about adding or removing "
                 "words, and with the manuscript evidence for the text. This is one of the "
                 "central claims to discuss, and it should be discussed with the actual texts "
                 "open.",
         "bible": [("revelation", 22, 18, 19), ("deuteronomy", 4, 2, 2)]},
        {"anchor": (13, 42), "id": "gentiles", "kind": "context", "tag": "Context",
         "body": "The book speaks often of Gentiles, a house of Israel, and a latter-day "
                 "gathering. LDS teaching reads this as its own mission. A Christian reader "
                 "will hear language that overlaps with Romans 11 and Ephesians 2, and should "
                 "notice where the book adds a distinct story about the Americas.",
         "bible": [("romans", 11, 25, 26)]},
    ],
    "2-nephi": [
        {"anchor": (2, 25), "id": "joy", "kind": "agreement", "tag": "Agreement",
         "body": "The most quoted sentence in the book: Adam fell that men might be, and men "
                 "are that they might have joy. The Bible also ties human existence to God's "
                 "good purpose, though it describes the fall as a rupture healed by Christ "
                 "rather than as a necessary step.",
         "bible": [("genesis", 3, 15, 15), ("romans", 5, 12, 12)]},
        {"anchor": (9, 7), "id": "infinite", "kind": "context", "tag": "Context",
         "body": "Jacob calls the atonement infinite and eternal, and says it must be infinite "
                 "because an infinite God made the demand. This is the book's most careful "
                 "statement of why the atonement is sufficient. Compare the argument of "
                 "Hebrews, which rests on the worth of the priest and the once-for-all "
                 "sacrifice.",
         "bible": [("hebrews", 10, 10, 14)]},
        {"anchor": (25, 23), "id": "grace", "kind": "contrast", "tag": "Contrast",
         "body": "This is the key verse for the LDS doctrine of grace: salvation is by grace, "
                 "after all we can do. The difference from the Protestant reading is not "
                 "whether grace is needed but whether any human work comes before it. Compare "
                 "the letter to the Ephesians and the letter of James, which together insist on "
                 "grace and on the fruit it produces.",
         "bible": [("ephesians", 2, 8, 9), ("james", 2, 17, 17)]},
        {"anchor": (31, 20), "id": "doctrine", "kind": "contrast", "tag": "Contrast",
         "body": "The doctrine of Christ here is faith, repentance, baptism, the Holy Ghost, "
                 "and enduring to the end. A Christian will recognise every element, and will "
                 "ask the further question: is Christ's work finished, or is it completed by "
                 "our obedience? Compare the book of Hebrews and the farewell discourse in "
                 "John.",
         "bible": [("john", 19, 30, 30), ("hebrews", 7, 27, 27)]},
    ],
    "jacob": [
        {"anchor": (5, 1), "id": "zenos", "kind": "context", "tag": "Context",
         "body": "Jacob quotes Zenos and Zenock, prophets who appear in the Book of Mormon but "
                 "not in the Bible. This is a real difference in the contents of the two "
                 "canons, and worth naming plainly rather than arguing about without the "
                 "texts.",
         "bible": [("luke", 24, 27, 27)]},
        {"anchor": (5, 70), "id": "olive", "kind": "agreement", "tag": "Agreement",
         "body": "The owner of the vineyard grieves over the tree and keeps sending servants. "
                 "The Bible uses the same image for Israel in Isaiah 5 and Romans 11, and the "
                 "parable's main point is shared: God is patient, and the harvest belongs to "
                 "him.",
         "bible": [("isaiah", 5, 1, 2), ("romans", 11, 17, 18)]},
        {"anchor": (7, 1), "id": "sherem", "kind": "contrast", "tag": "Contrast",
         "body": "Sherem denies Christ and asks for a sign; he confesses and dies. The Bible "
                 "tells a similar story about false teachers, but it also warns against reading "
                 "every death as a verdict from God (Luke 13:1-5). Note how the book's own "
                 "story works as evidence inside the narrative.",
         "bible": [("luke", 13, 4, 5)]},
    ],
    "enos": [
        {"anchor": (1, 12), "id": "assurance", "kind": "agreement", "tag": "Agreement",
         "body": "Enos is told that his sins are forgiven because of his faith in Christ. The "
                 "New Testament makes the same claim for everyone who believes, and seals it "
                 "with the witness of the Spirit. This is one of the closest points of contact "
                 "between the Book of Mormon and the gospel in the New Testament.",
         "bible": [("romans", 8, 16, 16), ("1-john", 1, 9, 9)]},
        {"anchor": (1, 11), "id": "enemies", "kind": "agreement", "tag": "Agreement",
         "body": "Enos prays for the Lamanites, the people who hated his own. That prayer is "
                 "close to the teaching of Jesus about loving enemies, and it is a fair place "
                 "to note agreement before moving to differences.",
         "bible": [("matthew", 5, 44, 44)]},
    ],
    "jarom": [
        {"anchor": (1, 11), "id": "archive", "kind": "context", "tag": "Context",
         "body": "The record mentions prophets, teachers and the law of Moses. The Book of "
                 "Mormon presents pre-Christian Israel in the Americas keeping the law while "
                 "looking forward to Christ, which is how this short book bridges Enos and "
                 "Omni.",
         "bible": [("deuteronomy", 6, 4, 5)]},
        {"anchor": (1, 14), "id": "plates", "kind": "context", "tag": "Context",
         "body": "Jarom explains that he writes no more because the plates are small. It is a "
                 "reminder that the Book of Mormon presents itself as an abridgement, not as a "
                 "complete record.",
         "bible": [("john", 21, 25, 25)]},
    ],
    "omni": [
        {"anchor": (1, 14), "id": "mulek", "kind": "context", "tag": "Context",
         "body": "Amaleki tells how the people of Zarahemla were found. The book says they "
                 "left Jerusalem when Zedekiah was carried away, and that they had no records "
                 "and had lost their language. This is the origin of the Mulekites, a people "
                 "unique to the Book of Mormon.",
         "bible": [("2-kings", 25, 7, 7)]},
        {"anchor": (1, 26), "id": "offering", "kind": "contrast", "tag": "Contrast",
         "body": "Amaleki says to come to Christ and offer a broken heart and a contrite "
                 "spirit, which is a sacrifice the book values highly. The Bible uses the same "
                 "language in Psalm 51, while the letter to the Hebrews argues that the only "
                 "sacrifice that removes sin has already been offered.",
         "bible": [("psalms", 51, 17, 17), ("hebrews", 10, 12, 12)]},
    ],
    "words-of-mormon": [
        {"anchor": (1, 4), "id": "small-plates", "kind": "context", "tag": "Context",
         "body": "Mormon explains that he found the small plates of Nephi and attached them "
                 "because they were pleasing to him and spoke of the coming of Christ. This is "
                 "the book's own explanation for the change of voice and content between "
                 "Omni and Mosiah.",
         "bible": [("2-timothy", 3, 16, 16)]},
        {"anchor": (1, 7), "id": "purpose", "kind": "agreement", "tag": "Agreement",
         "body": "Mormon says he does this for a wise purpose, and that he does not know all "
                 "things while the Lord does. The Bible makes the same claim about God's hidden "
                 "purpose in the affairs of his people, which makes this a fair point of "
                 "agreement.",
         "bible": [("proverbs", 19, 21, 21), ("romans", 8, 28, 28)]},
    ],
    "mosiah": [
        {"anchor": (3, 8), "id": "birth", "kind": "agreement", "tag": "Agreement",
         "body": "The angel tells King Benjamin that the child will be called Jesus Christ, "
                 "the Son of God, and that his mother will be called Mary. Luke tells the same "
                 "announcement with the same three notes: name, identity, and mother. The "
                 "wording differs, the claim agrees.",
         "bible": [("luke", 1, 31, 33)]},
        {"anchor": (3, 19), "id": "natural", "kind": "contrast", "tag": "Contrast",
         "body": "The natural man is an enemy to God until he yields to the Spirit. The Bible "
                 "speaks of the flesh and the Spirit in the same terms (Romans 7-8; Galatians "
                 "5), but it grounds the change in union with Christ rather than in a "
                 "cooperative yielding. The difference is real but narrower than it first "
                 "looks.",
         "bible": [("galatians", 5, 16, 17)]},
        {"anchor": (14, 5), "id": "isaiah53", "kind": "agreement", "tag": "Agreement",
         "body": "Abinadi quotes Isaiah 53 in full in Mosiah 14: the servant who is despised, "
                 "rejected and wounded for others. Both canons quote this passage; the "
                 "difference is who the servant is. This is the best place in the Book of "
                 "Mormon to compare the two readings of Isaiah directly.",
         "bible": [("isaiah", 53, 5, 5)]},
        {"anchor": (18, 8), "id": "covenant", "kind": "contrast", "tag": "Contrast",
         "body": "Alma's baptismal covenant asks people to be willing to bear one another's "
                 "burdens, mourn with those who mourn, and stand as witnesses of God. The Bible "
                 "ties baptism to repentance and faith, and ties love for one another to the "
                 "command of Christ. The overlap is large; the question is whether the covenant "
                 "adds obligation to grace.",
         "bible": [("1-peter", 3, 21, 21), ("john", 13, 34, 34)]},
        {"anchor": (29, 11), "id": "judges", "kind": "context", "tag": "Context",
         "body": "Mosiah hands power to the judges because the people want it. The book is "
                 "careful about kingship, and this chapter is its argument for government by "
                 "law and by consent — a distinctive political strand in the Book of Mormon.",
         "bible": [("1-samuel", 8, 7, 7)]},
    ],
    "alma": [
        {"anchor": (7, 10), "id": "bethlehem", "kind": "contrast", "tag": "Contrast",
         "body": "Alma prophesies that Christ will be born in the land of Jerusalem; the Bible "
                 "says Bethlehem, a village near Jerusalem, and Matthew quotes Micah for it. "
                 "LDS readers answer that the Book of Mormon is speaking of the region, as the "
                 "word 'land' allows; the objection is worth stating fairly.",
         "bible": [("micah", 5, 2, 2), ("matthew", 2, 5, 6)]},
        {"anchor": (32, 21), "id": "seed", "kind": "agreement", "tag": "Agreement",
         "body": "Alma calls faith a hope in things not seen and asks his hearers to plant the "
                 "word. Compare Hebrews 11:1 and the parable of the sower in Matthew 13: both "
                 "make faith a matter of what is hoped for, and the word a seed that grows.",
         "bible": [("hebrews", 11, 1, 1)]},
        {"anchor": (34, 8), "id": "atonement", "kind": "contrast", "tag": "Contrast",
         "body": "Amulek preaches that no sacrifice but Christ's can answer the demands of "
                 "justice, and that the law of Moses points to him. The argument is close to "
                 "Hebrews 10:1-14, and the difference appears when the Book of Mormon keeps "
                 "the law's ordinances alongside the finished work.",
         "bible": [("hebrews", 10, 1, 4)]},
        {"anchor": (40, 11), "id": "death", "kind": "contrast", "tag": "Contrast",
         "body": "Alma argues that the soul continues after death and that the resurrection "
                 "will reunite body and spirit. The Bible teaches both, but LDS teaching adds "
                 "a spirit world with a missionary programme. The added claim rests on the "
                 "Book of Mormon and the Doctrine and Covenants, not on this verse alone.",
         "bible": [("1-corinthians", 15, 20, 23)]},
        {"anchor": (42, 14), "id": "fall", "kind": "contrast", "tag": "Contrast",
         "body": "The fall is presented as a necessary step rather than only as a rupture. "
                 "Noah, Paul and the prophets describe the fall as real loss; the Book of "
                 "Mormon makes it a hinge in God's plan. This is the clearest doctrinal "
                 "difference the book introduces.",
         "bible": [("romans", 5, 18, 19)]},
    ],
    "helaman": [
        {"anchor": (5, 12), "id": "rock", "kind": "agreement", "tag": "Agreement",
         "body": "The rock of our Redeemer, the sure foundation, is a direct echo of the "
                 "Bible's foundation imagery. A Christian reader can say amen to this verse "
                 "without reservation; the difference in this book lies elsewhere.",
         "bible": [("matthew", 7, 24, 25), ("1-corinthians", 3, 11, 11)]},
        {"anchor": (5, 21), "id": "prison", "kind": "agreement", "tag": "Agreement",
         "body": "Nephi and Lehi are cast into the prison where Ammon had been held. The story "
                 "that follows, with fire and a voice, is close in shape to the prison scenes "
                 "in Acts. The book uses it as a sign that God vindicates his servants.",
         "bible": [("acts", 16, 25, 26)]},
        {"anchor": (14, 2), "id": "signs", "kind": "context", "tag": "Context",
         "body": "The book names signs of Christ's birth and death, including a day without "
                 "darkness and storms at his death. The Bible also records darkness at the "
                 "crucifixion. The Book of Mormon's added detail is a specific claim that "
                 "belongs to its own story.",
         "bible": [("matthew", 27, 45, 45)]},
        {"anchor": (12, 23), "id": "mercy", "kind": "agreement", "tag": "Agreement",
         "body": "Mormon says the Lord is merciful to those who will hear him. The Bible "
                 "says the same, and grounds it in the cross rather than in the patience of "
                 "the record-keeper. Mark this one as agreement and move on.",
         "bible": [("psalms", 103, 8, 8)]},
    ],
    "3-nephi": [
        {"anchor": (11, 7), "id": "beloved", "kind": "agreement", "tag": "Agreement",
         "body": "The Father's voice at the baptism, almost word for word as in Matthew, "
                 "Mark and Luke. This verse shows how close the two books can be and is the "
                 "strongest agreement in the book.",
         "bible": [("matthew", 3, 17, 17)]},
        {"anchor": (11, 27), "id": "one", "kind": "contrast", "tag": "Contrast",
         "body": "The Father, the Son and the Holy Ghost are one, and the Son is in the "
                 "Father and the Father in him. Quoted alone, this sounds like the Trinity; "
                 "LDS teaching reads it as unity of purpose between distinct beings, which is "
                 "the Godhead the LDS section describes. Compare John 10:30 and John 17:21, and "
                 "ask which reading fits both.",
         "bible": [("john", 10, 30, 30), ("john", 17, 21, 22)]},
        {"anchor": (12, 48), "id": "sermon", "kind": "agreement", "tag": "Agreement",
         "body": "The sermon repeats Matthew 5:48 almost exactly. Comparing the parallels "
                 "shows both how much the book shares with the Sermon on the Mount and where "
                 "it adjusts the wording.",
         "bible": [("matthew", 5, 48, 48)]},
        {"anchor": (18, 11), "id": "sacrament", "kind": "contrast", "tag": "Contrast",
         "body": "The sacrament here renews a covenant, in the same way the LDS temple "
                 "covenants do. The New Testament ties the supper to the new covenant in "
                 "Christ's blood (Luke 22:20; 1 Corinthians 11:25) rather than to a personal "
                 "covenant of obedience renewed week by week. This is a difference of framing "
                 "rather than of elements.",
         "bible": [("luke", 22, 20, 20)]},
        {"anchor": (27, 8), "id": "name", "kind": "contrast", "tag": "Contrast",
         "body": "The disciples ask what name to give the church, and are told to call it by "
                 "Christ's name. LDS teaching takes this as the pattern for its own name. The "
                 "New Testament uses 'church' without a single required title, so the "
                 "difference is about authority and restoration, not about a phrase.",
         "bible": [("matthew", 16, 18, 18)]},
    ],
    "4-nephi": [
        {"anchor": (1, 15), "id": "common", "kind": "agreement", "tag": "Agreement",
         "body": "No contention, no rich or poor, and all things common. The picture echoes "
                 "Acts 2:44-45 and Acts 4:32, and shows the same ideal of generosity in the "
                 "early community.",
         "bible": [("acts", 4, 32, 34)]},
        {"anchor": (1, 26), "id": "pride", "kind": "contrast", "tag": "Contrast",
         "body": "The peace ends when the people grow proud and divide into classes. The "
                 "Bible gives the same diagnosis of division (James 4:1-3), which makes this a "
                 "fair point of agreement about the human heart.",
         "bible": [("james", 4, 1, 2)]},
    ],
    "mormon": [
        {"anchor": (9, 9), "id": "unchanging", "kind": "agreement", "tag": "Agreement",
         "body": "God is the same yesterday, today and forever, and he is not a God of change. "
                 "The Bible says this in Malachi and in Hebrews, and the Book of Mormon uses it "
                 "to argue that miracles have not ceased.",
         "bible": [("hebrews", 13, 8, 8)]},
        {"anchor": (9, 19), "id": "miracles", "kind": "contrast", "tag": "Contrast",
         "body": "Mormon asks why God would cease to be a God of miracles. The Bible says the "
                 "signs were given for the apostolic testimony and that faith comes by hearing "
                 "(John 20:30-31; Romans 10:17). The argument from continuing miracles is "
                 "therefore a real point of disagreement about how revelation is confirmed.",
         "bible": [("john", 20, 30, 31)]},
        {"anchor": (8, 12), "id": "faults", "kind": "contrast", "tag": "Contrast",
         "body": "Moroni says that if there are faults in the book, they are the faults of a "
                 "man, but not of the doctrine. Compare the Bible's own readiness to show human "
                 "weakness inside the record. The distinction matters because it sets the "
                 "book's claim outside ordinary editorial criticism.",
         "bible": [("2-corinthians", 4, 7, 7)]},
    ],
    "ether": [
        {"anchor": (12, 6), "id": "evidence", "kind": "agreement", "tag": "Agreement",
         "body": "Faith is the substance of things hoped for, the evidence of things not seen, "
                 "and the Bible's chapter on faith says the same. The Book of Mormon's wording "
                 "echoes Hebrews 11 closely, which is either a sign of shared scripture or of "
                 "literary borrowing depending on the reader.",
         "bible": [("hebrews", 11, 1, 1)]},
        {"anchor": (12, 27), "id": "weakness", "kind": "agreement", "tag": "Agreement",
         "body": "The Lord tells Moroni that weakness is given so that humility and grace can "
                 "work, and that his grace is sufficient. Paul's thorn in 2 Corinthians 12 is "
                 "the obvious parallel, and both texts end in boasting of weakness.",
         "bible": [("2-corinthians", 12, 9, 9)]},
        {"anchor": (15, 29), "id": "destruction", "kind": "context", "tag": "Context",
         "body": "The Jaredites destroy themselves in civil war. The book uses their end as a "
                 "warning to the later peoples of the record, and the pattern repeats in "
                 "Mormon 6. This is the volume's own theology of history.",
         "bible": [("proverbs", 16, 18, 18)]},
    ],
    "moroni": [
        {"anchor": (7, 47), "id": "charity", "kind": "agreement", "tag": "Agreement",
         "body": "Charity is the pure love of Christ, and the sermon leans on 1 Corinthians "
                 "13. A Christian will find almost nothing to argue with in Moroni 7; it is "
                 "the book's most biblical chapter.",
         "bible": [("1-corinthians", 13, 4, 7)]},
        {"anchor": (8, 12), "id": "infants", "kind": "contrast", "tag": "Contrast",
         "body": "Moroni rejects the baptism of infants because they cannot repent. The "
                 "practice he rejects is not the practice of the churches that baptise infants "
                 "out of covenant grace. The argument is with a position most paedobaptist "
                 "churches do not hold.",
         "bible": [("acts", 2, 39, 39)]},
        {"anchor": (10, 4), "id": "ask", "kind": "caution", "tag": "Caution",
         "body": "The book's closing invitation is to ask God whether it is true, with a "
                 "sincere heart and real intent, and to remember God's mercy. A Christian "
                 "should answer honestly: we do ask God, and we test any spirit by the "
                 "apostolic faith already given. The invitation is not a trick; it is a "
                 "genuine religious claim, and the answer has to be argued, not merely "
                 "asserted.",
         "bible": [("1-john", 4, 1, 3), ("galatians", 1, 8, 9)]},
    ],
}


def load_books_index():
    with open(BOOKS_INDEX, encoding="utf-8") as fh:
        data = json.load(fh)
    return {b["slug"]: b["name"] for b in data["books"]}


BOOK_NAMES = load_books_index()


def llt_verse(slug, chapter, verse):
    path = os.path.join(LLT, slug, f"{chapter}.json")
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    for item in data["verses"]:
        if item["number"] == verse:
            return item["text"]
    raise SystemExit(f"missing verse {slug} {chapter}:{verse}")


def bible_quote(slug, chapter, start, end):
    name = BOOK_NAMES[slug]
    texts = [llt_verse(slug, chapter, v) for v in range(start, end + 1)]
    ref = f"{name} {chapter}:{start}" + (f"-{end}" if end != start else "")
    verse_text = " ".join(texts)
    url = f"https://llt.rootedapp.space/bible/{slug}/{chapter}/"
    return (
        f'<p>&ldquo;{html.escape(verse_text)}&rdquo;</p>'
        f'<p class="cite"><a href="{url}">{html.escape(ref)}</a> &middot; Living Legacy Translation</p>'
    )


def parse(raw):
    text = raw.replace("\r\n", "\n")
    start = text.index("THE FIRST BOOK OF NEPHI HIS REIGN AND MINISTRY (1 Nephi)")
    end = text.index("*** END OF THE PROJECT GUTENBERG EBOOK")
    body = text[start:end]

    # Locate each book heading in order, after the previous one.
    positions = []
    cursor = 0
    for book in BOOKS:
        pattern = re.compile(r"^\s*" + re.escape(book["heading"]) + r"\s*$", re.M)
        match = pattern.search(body, cursor)
        if not match:
            raise SystemExit(f"heading not found: {book['heading']}")
        positions.append((book, match.start()))
        cursor = match.end()
    parsed = []
    for i, (book, pos) in enumerate(positions):
        stop = positions[i + 1][1] if i + 1 < len(positions) else len(body)
        chunk = body[pos:stop]
        parsed.append((book, parse_book(chunk)))
    return parsed


VERSE_RE = re.compile(r"^(?:(?:\d+ )?Nephi )?(\d+):(\d+)\s+(.*)$")


def parse_book(chunk):
    lines = chunk.split("\n")
    chapters = {}
    current_chapter = None
    current_verse = None
    pending = []

    def flush():
        nonlocal current_verse
        if current_chapter is not None and current_verse is not None:
            raw = " ".join(pending).strip()
            chapters[current_chapter][current_verse] = cleanup(raw)
        current_verse = None
        pending.clear()

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        chapter_match = re.match(r"^.+? Chapter (\d+)$", stripped)
        if chapter_match:
            flush()
            current_chapter = int(chapter_match.group(1))
            chapters.setdefault(current_chapter, {})
            continue
        verse_match = VERSE_RE.match(stripped)
        if verse_match:
            flush()
            if current_chapter is None:
                current_chapter = 1
                chapters.setdefault(1, {})
            current_verse = int(verse_match.group(2))
            pending.append(verse_match.group(3))
            continue
        if current_verse is not None:
            pending.append(stripped)
        # else: book heading or summary paragraph before verse 1, ignored
    flush()
    return {ch: chapters[ch] for ch in sorted(chapters)}


def cleanup(text):
    text = text.replace("\u00ad", "")
    text = re.sub(r"(\w)-\s+(\w)", r"\1-\2", text)  # keep real hyphens
    text = re.sub(r"\s+", " ", text).strip()
    return text


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name} | Book of Mormon | LDS Rooted</title>
<meta name="description" content="Read {name} in the 1830 Book of Mormon text, with {note_count} notes that compare it to the Bible.">
<link rel="canonical" href="https://lds.rootedapp.space/bom-{slug}.html">
<meta property="og:title" content="{name} | Book of Mormon | LDS Rooted">
<meta property="og:description" content="The full text of {name} with comparison notes.">
<meta property="og:type" content="article">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400..700;1,400..700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/compare.css">
</head>
<body>
<div class="container">

  <header class="site-header">
    <a class="logo" href="index.html"><span class="dot"></span>LDS Rooted · Scripture</a>
    <nav class="site-nav" aria-label="Section">
      <a href="index.html">Home</a>
      <a href="book-of-mormon.html" class="here">Book of Mormon</a>
      <a href="dc.html">Doctrine &amp; Covenants</a>
      <a href="pearl.html">Pearl of Great Price</a>
      <a href="history.html">History</a>
      <a href="https://lds.rootedapp.space/">Full LDS library</a>
      <a href="https://apologetics.rootedapp.space/">All traditions</a>
    </nav>
  </header>

  <nav class="crumb" aria-label="Breadcrumb">
    <a href="https://apologetics.rootedapp.space/">Apologetics</a><span>›</span>
    <a href="index.html">LDS Rooted</a><span>›</span>
    <a href="book-of-mormon.html">Book of Mormon</a><span>›</span>
    <strong>{name}</strong>
  </nav>

  <main>
    <h1>{name}</h1>
    <p class="meta">1830 first edition &middot; {chapter_count} chapter{chapter_s} &middot; {verse_count} verses &middot; {note_count} comparison notes</p>
    <p class="lede">{intro}</p>

    <div class="callout plain">
      <h4>How to read this book beside the Bible</h4>
      <p>{angle}</p>
    </div>

    <p>{use}</p>

    <div class="mark-hint">The text below is the public-domain 1830 edition, unchanged except for the joining of line breaks. Numbered notes open in a panel; the Bible side of each note is quoted from the Living Legacy Translation.</div>

{chapters}

    <section class="notes">
      <h3>Comparison notes</h3>
      <ol class="note-list">
{notes}
      </ol>
    </section>

    <div class="sources">
      <h3>Sources</h3>
      <ul>
        <li><em>The Book of Mormon</em>, 1830 first edition. <a href="https://www.gutenberg.org/ebooks/17">Project Gutenberg eBook #17</a>, public domain in the United States. The text is reproduced without doctrinal correction; later LDS editions differ in verse division and some wording.</li>
        <li>Bible quotations: Living Legacy Translation, <a href="https://llt.rootedapp.space/bible/">read the chapters</a>.</li>
        <li>Chapter and verse counts follow this edition; the current LDS edition numbers a few chapters differently.</li>
      </ul>
    </div>

    <div class="pager">
      <a href="{prev}">{prev_label}</a>
      <a href="book-of-mormon.html">&uarr; All fifteen books</a>
      <a href="{next}">{next_label}</a>
    </div>
  </main>

  <footer class="site-footer">
    <span>Rooted Apologetics · <a href="https://lds.rootedapp.space/">full LDS library</a></span>
    <span>Book of Mormon text: 1830 edition, public domain. Bible: LLT.</span>
  </footer>
</div>
<script src="assets/compare.js" defer></script>
</body>
</html>
"""


def build():
    if not os.path.exists(RAW):
        raise SystemExit(f"missing source text at {RAW}. Download Project Gutenberg #17 first.")
    with open(RAW, encoding="utf-8") as fh:
        raw = fh.read()
    parsed = parse(raw)

    summary = []
    for index, (book, chapters) in enumerate(parsed):
        notes = NOTES.get(book["slug"], [])
        anchors = {(n["anchor"][0], n["anchor"][1]): n for n in notes}
        chapter_html = []
        for ch_num, verses in chapters.items():
            rows = []
            for v_num, text in verses.items():
                marker = ""
                note = anchors.get((ch_num, v_num))
                if note:
                    marker = (f'<button class="fn" data-note="{note["id"]}" '
                              f'aria-label="Note on {book["name"]} {ch_num}:{v_num}">'
                              f'{notes.index(note) + 1}</button>')
                rows.append(f'      <div class="v"><span class="num">{v_num}</span>'
                            f'<span class="t">{html.escape(text)}{marker}</span></div>')
            chapter_html.append(
                f'    <h2 id="ch{ch_num}">Chapter {ch_num}</h2>\n'
                f'    <div class="verse-block">\n' + "\n".join(rows) + "\n    </div>"
            )
        note_items = []
        for n in notes:
            bible_html = "".join(bible_quote(*b) for b in n.get("bible", []))
            note_items.append(
                f'        <li class="note" id="note-{n["id"]}" data-kind="{n["kind"]}">\n'
                f'          <span class="note-tag">{n["tag"]} &middot; {book["name"]} '
                f'{n["anchor"][0]}:{n["anchor"][1]}</span>\n'
                f'          <p>{n["body"]}</p>\n'
                f'          {bible_html}\n'
                f'        </li>'
            )
        verse_count = sum(len(v) for v in chapters.values())
        prev_book = BOOKS[index - 1] if index > 0 else None
        next_book = BOOKS[index + 1] if index + 1 < len(BOOKS) else None
        page = PAGE.format(
            name=book["name"], slug=book["slug"], intro=book["intro"],
            angle=book["angle"], use=book["use"],
            chapter_count=len(chapters),
            chapter_s="" if len(chapters) == 1 else "s",
            verse_count=f"{verse_count:,}", note_count=len(notes),
            chapters="\n\n".join(chapter_html),
            notes="\n".join(note_items),
            prev=f"bom-{prev_book['slug']}.html" if prev_book else "book-of-mormon.html",
            prev_label=f"&larr; {prev_book['name']}" if prev_book else "&larr; Book of Mormon",
            next=f"bom-{next_book['slug']}.html" if next_book else "book-of-mormon.html",
            next_label=f"{next_book['name']} &rarr;" if next_book else "Book of Mormon &rarr;",
        )
        path = os.path.join(OUT, f"bom-{book['slug']}.html")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(page)
        summary.append((book["name"], len(chapters), verse_count, len(notes),
                        os.path.getsize(path) // 1024))

    print(f"{'book':<16}{'ch':>4}{'verses':>8}{'notes':>7}{'KB':>7}")
    for name, ch, vc, nc, kb in summary:
        print(f"{name:<16}{ch:>4}{vc:>8}{nc:>7}{kb:>7}")
    total_ch = sum(s[1] for s in summary)
    total_v = sum(s[2] for s in summary)
    print(f"{'TOTAL':<16}{total_ch:>4}{total_v:>8}{sum(s[3] for s in summary):>7}")
    return summary


if __name__ == "__main__":
    build()
