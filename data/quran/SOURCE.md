# Qur'an source data

| File | What it is |
| --- | --- |
| `pickthall.json` | Complete Qur'an, 114 suras, 6,236 verses, English of Marmaduke Pickthall, *The Meaning of the Glorious Koran* (1930). Array of `{id, verses:[{id, translation}]}`. |
| `chapters.json` | Sura metadata: Arabic name, transliteration, English meaning, `type` (`meccan` / `medinan`), `total_verses`. |
| `manifest.json` | Project manifest: verse counts, script list, licence summary, attribution. |
| `translations_index.json` | Edition index from the same project; records the Pickthall licence and source. |

## Source

- Translation: <https://quran-json.risanb.com/translations/en-pickthall/quran.json>
- Chapter metadata: <https://quran-json.risanb.com/chapters.json>
- Index: <https://quran-json.risanb.com/translations/index.json>
- Upstream data chain recorded by that project: <https://cdn.jsdelivr.net/gh/fawazahmed0/quran-api@1/editions/eng-mohammedmarmadu.json>

## Licence

From `translations_index.json`, edition `english_pickthall`:

> Public domain. Marmaduke Pickthall, The Meaning of the Glorious Koran, 1930. Author died 1936,
> so out of copyright in life+70 jurisdictions since 2007 and in the US since 1 January 2026.

Chapter metadata (names, revelation place, verse counts) comes from Tanzil.net under CC BY 3.0.

## Checks run by `scripts/build_quran.py`

- 114 suras.
- 6,236 verses in total.
- Every sura's verse count matches `chapters.json`.
- Verse numbers are contiguous from 1 in every sura.

Rebuild the reader with `python3 scripts/build_quran.py`. It writes `islam/quran.html` and
`islam/sura-001.html` … `islam/sura-114.html`.
