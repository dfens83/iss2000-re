# Career text: what was read, how, and how it was translated

Date: 2026-12-25. Method: static analysis of the NA Rev 1 ROM. English text:
`patches/career-text-en.json` (script, ROM offset, length, our translation).
The original Japanese wording is not in the repository.

## Findings

- 879 of 4,799 career scripts still held Japanese. 4,335 entries were
  translated: 3,583 in the story and 752 in the developer test area
  (ROM `0x5F0F40`-`0x5F7410`).
- Correction (0.2.0): the first scan read only the scripts and skipped lone
  syllables, so 0.1.0 still showed unreadable names. Texts outside the scripts
  are at ROM `0x57097C`-`0x573480`: calendar, events, kick-off words and names.
  0.2.0 covers them (141 names and words, the calendar) and 50 lone syllables.
  The scan still counts 12 there: old copies of 7 names and 5 events that were
  moved; no pointer leads to them.
- Three characters (Sawada, Miyamoto, Takeda) take their name from the chosen
  country (tables with up to 24 countries). **For Brazil, China and Turkey the ROM only
  holds "(Brazil)", "(China)", "(Turkey)"**: names never filled in. Kept.
- **Kanji codes follow the JIS X 0208 order** (`tools/kanji_order.py`, readings in `notes/kanji-readings.txt`), which is
  sorted by Chinese-style reading (index `0xFE` up): for
  example the codes read "sei" are neighbours. This allowed a second check of
  each kanji guessed from context.
- **The characters have names.** The test area lists them with their number,
  which confirms the reading: team-mates 1 Miyamoto, 2 Takeda, 3 Yoshida
  (captain), 4 Sano, 5 Nishizawa, 6 Tanaka, 7 Ishii; rivals Kiyama, Shimizu,
  Koga, Moriyama; foreign rivals Giovanni, Carlos, Culvan, Heinrich. From the
  dialogue only: rival Sawada, coaches Kitoh and Ohbayashi, and the girls Mami,
  Miyako, Kurumi and Ayano. How a name is pronounced is partly a guess.
- The test area also names what the career has: 23 skills, about 30 traits,
  32 items, 19 injuries and illnesses, 30 backgrounds, and a match calendar
  (selection, 2 practice matches, 8 domestic matches, Masters League, Masters
  Cup, friendly, 3 mini games).

## Origin of each item

| Item | Origin |
|------|--------|
| Kitoh, Ohbayashi, Culvan, Jinguji, Yoshida, Sano, Nishizawa, Tanaka, Ishii, Kiyama, Shimizu, Koga, Moriyama, Giovanni, Mami, Miyako, Kurumi, Ayano | extracted: Latin name tags in the ROM (ROM `0x571858`-`0x573480`) |
| Carlos, Heinrich | inferred: the tags read "Calros" and "Heinrih"; taken as typing errors |
| Foreign names per country (Moore, Laudrup...) | sound extracted (katakana), spelling inferred |
| Naoki, Shinta, Toshihiko, Hikaru, Busujima | inferred: kanji without a font, read by code order. Shinta and Hikaru replace the wrong Shinzo and Satoru since patch 0.2.2 |
| Story and test text without `"kanji"` | kana extracted, English wording ours |
| Text with `"kanji": 1`, calendar, events | meaning partly inferred |
| Lone syllables (`"stutter"`) | sound extracted, English rendering free |

## Certainty

- `"kanji": 1` marks 2,526 entries whose meaning depends on kanji read from
  context. The table below lists the readings used; about 250 lines also hold
  a rare kanji that was only understood from the sentence. Errors are possible,
  mostly in item and trait names of the test area.
- Osaka dialect and jokes (Sano, the coaches) were made plain English.
- Not translated: Japanese club names and positions in the main game (ROM
  `0x319EDC`-`0x31A1C0`); whether the game can show them is not known. Two lines hold only a symbol
  between punctuation (scripts `0xB3D`, `0xB3E`).
- Text inside images was not searched.

## How the text is put back

See `tools/career_text.py`. English takes one byte per letter, Japanese two.
Bodies are packed again inside their two blocks and the script table
(ROM `0x52AA30`) and seven inner pointers (ROM `0x52AA08`-`0x52AA20`) are
updated. Names longer than their room go to free space at the end of the
second block (ROM `0x596C58`), with their pointers updated. No other pointer into these blocks was found in ROM
`0x519050`-`0x606000`.

## Kanji codes

Our readings are in `notes/kanji-readings.txt` (index = character). They are
**inferred**: the JIS order and the keyboard syllable limit what a code can be,
the context chose among the rest. `python3 tools/kanji_order.py <code>` lists
the characters that fit a code.

## Correction: wrong kanji readings (2026-12-25)

**The error.** The NA ROM has kanji codes but no kanji font, so the first
translation read each code from the context of its sentence. We assumed the
codes were sorted by Chinese-style reading, but did not test every reading
against that order, and we wrote some guesses into the patch as names.

**How it was found.** The codes follow the order of the JIS X 0208 standard
(level 1). A reading must therefore lie between its known neighbours. Of our
348 readings at that point, 345 fitted and three did not. The Japanese
name-entry keyboard (ROM `0x318E30`, syllables `0x319BF0`) gives a second,
independent limit: the first syllable of each code's row.

| Code | First reading | Correction | Basis | Effect on the English text |
|------|---------------|------------|-------|----------------------------|
| `0x154` | 実 | 果 | JIS order, context | none, meaning was right |
| `0x239` | 充 | 効 | JIS order, context | none, meaning was right |
| `0x484` | 十 (ten) | 百 (hundred) | JIS order, context | script `0x820`: "ten men" should be "hundred men"; script `0x122E`: "guide" should be "encyclopedia" |
| `0x236` | read as Satoru | 光, Hikaru | only two characters fit; row "ko"; the same code is in the word for sightseeing (ROM `0x5CDD6D`) | first name of Busujima |
| `0x3A5` | read as Shinzo | 太, Shinta | row "ta"; of the seven characters that fit, the only one usual in names | first name of Miyamoto (Japan) |
| `0x1D4` | read as "Airport" | likely 橋, "Bridge" | row "ki"; several characters fit | script `0x1054`, place 5-N |

**Certainty.** That the first readings are wrong is shown by ROM data. The
corrections are still *inferred*: order and syllable narrow the choice, and
context picks among what is left. The last two rows are the weakest.

**Limits of the check.** The readings list already holds the corrections, and
later readings were chosen to fit, so a full score in `tools/kanji_order.py`
shows consistency, not proof. A wrong character that happens to fit the order
is not detected.

**State.** The lines are corrected in patch 0.2.1. The two first names are
corrected in 0.2.2 (owner decision). Their characters are well supported, their
pronunciation is the usual one but is not in the ROM: no kana spelling was found
(ROM `0x500000`-`0x606000`). Hikari, Akira and Masata are other readings.

**Rule from now on.** Check a kanji reading with `tools/kanji_order.py` before
it is used in a translation.

## Second reading of the kanji: lines to correct (2026-12-25)

All kanji used by the career text but one (`0x561`, script text at one place)
now have a reading: 695 in `notes/kanji-readings.txt`. All follow the JIS
order. 331 are new; each was chosen by context among the characters the order
allows, so the readings stay *inferred*. The 397 distinct lines with a new
reading were read again against our English (for test menu pairs, one of each).

**The 23 lines with a wrong meaning are corrected in patch 0.2.1** (owner
decision, 2026-12-25). The weaker cases are not changed. English
is ours.

Wrong meaning (23 lines):

| ROM | Script | 0.2.0 | 0.2.1 | Basis |
|-----|--------|-------|----------|-------|
| `0x590EA6` | `0x820` | Oh, that was close! 'Beating ten men'. | Oh, that was close! 'Beating a hundred men'. | hundred, not ten |
| `0x590F1C` | `0x820` | What's this 'beating ten men' thing?) | What's this 'beating a hundred men' thing?) | same |
| `0x5F3D37` | `0x122e` | Soccer World guide: get | Soccer World encyclopedia: get | encyclopedia |
| `0x5F3D59` | `0x122e` | Soccer World guide: discard | Soccer World encyclopedia: discard | same |
| `0x5F4EE9` | `0x1054` | Airport | Bridge | only one character fits between its neighbours |
| `0x58664C` | `0x724` | It's a daily special | It's a crucifix | "character ten" + "frame" = cross |
| `0x5866B3` | `0x72b` | It's the daily special. | It's a crucifix. | same |
| `0x5885CB` | `0x74a` | Believe in your own talent more. | Trust your own judgment more. | judgment |
| `0x5894F9` | `0x769` | W-What?! He read me. | W-What?! Caught so easily?! | easily |
| `0x591B6E` | `0x5d1` | I failed in no time... | Knocked them down in no time... | knock down; an unknown person did it |
| `0x58CC8F` | `0x7c1` | I felt like something was left over. | You seemed to be unsure about something. | be in doubt |
| `0x58D9B1` | `0x7d6` | I'm Sano! | I'm Hideki Sano! | first name was left out; pronunciation is a guess |
| `0x5930C7` | `0x84e` | Chase the ball | Pick up the ball | pick up |
| `0x59B435` | `0xf2b` | You sure do reckless things. | Think hard about what you did. | reflect |
| `0x5C4FEB` | `0xb35` | That's Sawada over there! | That's Sawada next to Ishii! | next to |
| `0x5EE49F` | `0x947` | Oh, what a beautiful silk stole. | Oh, a stole with a beautiful pattern. | pattern |
| `0x5D307E` | `0xc9a` | Aren't you in a slump all year? You ball freak) | Aren't you in a slump all year? You ball polisher!) | polish |
| `0x5F31FB` | `0x11bb` | Praise lover: add | Good dancer: add | dance |
| `0x5F320F` | `0x11bb` | Praise lover: remove | Good dancer: remove | same |
| `0x5F3B47` | `0x121c` | Heart rate monitor: get | Lactate meter: get | lactic acid |
| `0x5F3B63` | `0x121c` | Heart rate monitor: discard | Lactate meter: discard | same |
| `0x5F46FF` | `0x126c` | Get pneumonia | Get tooth decay | decayed tooth |
| `0x5F470F` | `0x126c` | Cure pneumonia | Cure tooth decay | same |

Weaker cases, wording or partly missing (5 lines):

| ROM | Script | 0.2.0 | Proposed | Basis |
|-----|--------|-------|----------|-------|
| `0x59385D` | `0x875` | Ballad of the Soccer Spirit | Ballad of the Blue Spirit | first character uncertain |
| `0x58549C` | `0x6f5` | 'Rival' | 'Mighty foe' | "rival" is too weak |
| `0x581C5F` | `0x64e` | So here's what I've been thinking... | So here's what I've always thought... | "always" was left out |
| `0x5F3D97` | `0x1231` | Novel 'Samurai': get | Novel 'The Samurai's Will': get | half of the title was left out |
| `0x5F3DB5` | `0x1231` | Novel 'Samurai': discard | Novel 'The Samurai's Will': discard | same |

The two first names (Satoru, Shinzo) are in the correction table above.
Not proposed as errors: free renderings whose meaning holds.

## Outside check of the kanji (2026-12-26)

Source: the cast list of the career ("Success") mode of the Japanese version
in the Japanese Wikipedia article on *Jikkyou J.League 1999 Perfect Striker 2*
(read 2026-12-26; link in `docs/sources.md`). It was found after our readings were made, so it is an
independent check. It is an *external* source, not ROM data.

- **49 of our 695 readings are confirmed**: our codes for the published names
  occur in the ROM text. Among them the names that were in doubt: Miyamoto
  Shinta, Busujima Hikaru, Sano Hideki, Takeda Toshihiko, Sawada Naoki, Osanai
  Mami, Kujo Miyako, Yokosuka, and Akiko (`0x586CDD`).
- The list confirms the characters, **not the pronunciation**: it gives no
  reading aid. Hikaru, Shinta and Hideki stay *inferred* in sound.
- It names Busujima as a photographer. Whether our "Reporter" in the test
  menu (`0x5F5F86`) is the same person was not checked.
- Full names it gives where the NA ROM only has "(surname)" (leads, **not
  applied**): Otonashi (Ayano), Jinguji (Sakurako), Abe Nobuo, Umino Akiko,
  Paolo Giovanni, Stefan Heinrich, Marcel Culvan. Carlos Oliveira agrees with
  the dialogue. The romanization is ours.

How far the ROM alone fixes a reading (candidates between the neighbours, all
others taken as right): 1 for 57 codes, 2-3 for 127, 4-10 for 335, more for
176. The order limits a reading, context has to decide.

**Reliable ways to settle the rest**, best first:

1. The kanji font of the Japanese cartridge (`NPSJ`), from an owned copy. If its
   text uses the same codes, each glyph shows its character. Not checked: we
   have no dump.
2. The official guide to the Success mode (Konami, September 1999, ISBN
   9784575161861): the contents list characters, items, skills, traits and
   all events. Good for names and the test menu terms.
3. The text of the European version, for the meaning only; whether its story
   is the same is not known (`docs/study-eu-port.md`).

No ready character table and no translation of this game were found on the web.
