# Call-Agent Background Audio Assets

Public seamless-looping background audio tracks mastered for Vapi phone personas (all sourced from Public Domain Mark 1.0 recordings):

- `switchboard-christmas.wav` — U.S. Marine Band *We Wish You a Merry Christmas* + Tchaikovsky *The Nutcracker (Chinese Dance)*
- `lenny-quiet-library.wav` — Schumann *Scenes from Childhood, Op. 15* + subtle quiet library room warmth
- `tony-italian-restaurant.wav` — Enrico Caruso *Tarantella sincera* + *O Sole Mio* + subtle kitchen/trattoria ambience
- `keith-construction-site.wav` — Valentino Public Domain jobsite ambience + power drill, table saw, and hammering
- `glenda-cozy-fireplace.wav` — Red Library crackling fireplace + 1907 *Southern Roses Waltz* antique parlor Victrola
- `clara-fairytale-harp.wav` — Solo concert harp (*The Harp That Once Thro' Tara's Halls*) + castle hall shimmer & breeze

## Glenda (cozy fireplace / old-timey parlor)

Two layers: a crackling fire, and a 1907 waltz playing on a Victrola across the room.

- `glenda-cozy-fireplace-v3.wav` — **current.** The same loop as v2 with only the fire turned down by **9 dB**. The waltz is at exactly the level it had in v2 (the same recording, processing and gain). Nothing was re-recorded or filtered: the loop was rebuilt from the original layers with one number changed.
  - Fire: **Small Crackling Fire** (bed) and **Clear Crackling Flames** (eight short extra bursts), Red Library sound effects, Internet Archive, Public Domain Mark 1.0: https://archive.org/details/Red_Library_Fire
  - Music: **Southern Roses Waltz** (1907 recording), Library of Congress National Jukebox via Internet Archive, Public Domain Mark 1.0: https://archive.org/details/loc-jukebox-125528-southern-roses-waltz
  - Format: mono 16 kHz, 16-bit WAV, 92 s seamless loop, -36.9 dBFS RMS, -24.9 dBFS peak (v2 was -32.5 / -22.0; the drop is all fire).
  - Balance, measured on the separate layers: at full bandwidth the fire was 5.5 dB louder than the waltz in v2 and is 3.5 dB quieter than it in v3. Band-limited like a phone line (300 to 3400 Hz) the fire was 1.4 dB louder than the waltz and is now 7.6 dB quieter. The loudest crackle peaks went from about 5 dB above the loudest music peaks to about 4 dB below them.
  - To change the balance: edit `FIRE_GAIN_DB` in `build-glenda-v3.py` (0 gives the v2 balance) and publish under a new file name.
- `glenda-cozy-fireplace-v3-conference.wav` — v3 with the whole mix 4 dB louder (-32.9 dBFS RMS), same balance. Used automatically on 3-way (Twilio conference) calls only. With the fire turned down, v3 would sit at about -47 dBFS on the line, too close to the level (about -49 dBFS for 2.5 s) at which the conference mixer mutes a quiet participant; this version sits at about -43 dBFS, the same margin as the other loops.
- `glenda-cozy-fireplace-v2.wav` — superseded (fire too loud). Kept because Vapi caches background audio by URL, and as the way back.
- `glenda-cozy-fireplace.wav` — v1, the same mix as v2 but 13 dB louder overall. Superseded.
- `build-glenda-v3.py` — the build script, with the source URLs. It reproduces v2 when `FIRE_GAIN_DB` is 0.

## Suson Wong (grocery store produce department)

- `suson-grocery-store-v2.wav` — **current.** A real supermarket with shoppers murmuring, and every few seconds one separate, recognisable store sound: produce bags rustling, a shopping cart rolling past, crates being set down, a few scanner beeps from a checkout across the store, a PA chime with a muffled announcement, a receipt printer. No music, no words you can make out. Everything is a real recording from Freesound, all CC0 1.0 (public domain dedication, free for any use, no credit required).
  - The bed:
    - **Supermarket Ambience** by neilraouf (a supermarket in Switzerland; the first 3.6 s, where someone speaks close to the microphone, are left out): https://freesound.org/people/neilraouf/sounds/617520/
    - **supermarket ambience** by waweee (a supermarket in the centre of Prague, full of people; the low murmur): https://freesound.org/people/waweee/sounds/370969/
  - Twelve events in the 80 seconds, at irregular spacing:
    - Produce bags (3 s, 47 s, 75 s): **Plastic bags rustling** by Caitlin_100: https://freesound.org/people/Caitlin_100/sounds/365520/ and **Plastic Grocery Bag Foley** by UnplugTheFridge: https://freesound.org/people/UnplugTheFridge/sounds/531073/
    - Shopping cart rolling past (18 s, and further off at 62 s): **Shopping Cart 01** by Sonicorchestra (recorded in a store): https://freesound.org/people/Sonicorchestra/sounds/434885/
    - Crates set down and stacked (28 s, 70 s): **kitchen restaurant plastic crates handling stack** by kyles: https://freesound.org/people/kyles/sounds/637634/
    - Checkout across the store, about five faint scanner beeps each time (10 s, 53 s): two short pieces of the Swiss supermarket recording above, given a room tail
    - Receipt printer across the store (57 s): **Receipt printer at checkout** by Soundscape_Leuphana (recorded in a supermarket): https://freesound.org/people/Soundscape_Leuphana/sounds/210094/
    - PA chime (36 s): **Store Public Addess Chimes2** by nigelcoop: https://freesound.org/people/nigelcoop/sounds/238428/ followed by a muffled announcement (39 s), 4.6 s of the PA in **Supermarket Ambience** by rocketchicken: https://freesound.org/people/rocketchicken/sounds/421858/ narrowed to 350 to 1300 Hz and drowned in room tail so that only the sound of a PA is left
  - Processing: rumble below about 220 Hz removed; the Swiss recording's own scanner beeps (one every couple of seconds) turned down 14 dB so the checkout is not a constant beeping; loudest clatters softened and lulls lifted a little; each event levelled so its loudest moment is 3 to 6 dB above the bed in the phone band (300 to 3400 Hz); ends crossfaded over 3 s so it loops without a seam, with no event across the loop point. Made from Freesound's MP3 previews. This derived file is also released as CC0 1.0.
  - Format: mono 44.1 kHz, 16-bit WAV, 80 s seamless loop, -32.0 dBFS RMS, -12.0 dBFS peak. Band-limited like a phone line: -33.8 dBFS RMS; the bed sits at about -34.5 and the loudest event moment at -28.7.
  - Checked for words two ways. The whole loop was played, 12 dB louder than it is in the file, into Deepgram nova-3: it heard no words. Then a silent 100 s test call was made with the loop as the background, and Vapi's own transcript of the assistant's side (which is where a stray word would end up in a call log) was empty.
  - Measured on that test call it plays at -42.2 dBFS on the line (Vapi plays background audio roughly 10 dB under the file), the same as Marty's bar loop; no 2.5 s stretch peaks lower than -43.4 dBFS, and nothing falls under -49. That keeps it clear of the level (about -49 dBFS for 2.5 s) at which a Twilio 3-way conference mutes a quiet participant, so no separate conference version is needed. Suson's voice on a test call was about -20 dBFS.
- `suson-grocery-store-v1.wav` — superseded within the hour. The same mix with the Swiss recording starting at its beginning, where a voice close to the microphone was written down by Vapi's transcript as a stray word ("Godfather") once per loop. Kept because Vapi caches background audio by URL.
- `build-suson-grocery-v2.py` — the build script, with the source URLs, the timing of every event and how far each sits above the bed. Needs numpy, scipy and macOS `afconvert`.

## Marty Zingerman (bad stand-up comedian)

- `marty-comedy-bar-v3.wav` — **current.** A real pub recording: people talking indistinctly, with glasses clinking now and then. No music, no words you can make out.
  - Room: **Pub Ambience** by JWS24 (CC0 1.0), recorded in a pub in the East Midlands in 2003: https://freesound.org/people/JWS24/sounds/790756/
  - Eight glass and bottle clinks laid over it, all real recordings, all CC0 1.0:
    - **Wine Glass Clinks (5), Heavy** by CHallSmith: https://freesound.org/people/CHallSmith/sounds/870720/
    - **Bottles clink 1** by beansqueso31: https://freesound.org/people/beansqueso31/sounds/233715/
    - **Two Small Wine Glasses Clinking Sound** by olehenriksen: https://freesound.org/people/olehenriksen/sounds/771254/
    - **Glass Clink2** by RoyalRose: https://freesound.org/people/RoyalRose/sounds/560297/
    - **Glass Clink Free** by AardsReal: https://freesound.org/people/AardsReal/sounds/842180/
  - Processing: rumble below 120 Hz removed, ends crossfaded over 3 s so it loops without a seam, levelled for phone playback, loudest bursts softened, quietest lulls lifted a little so the sound does not drop out on 3-way conference calls. Made from Freesound's MP3 previews. This derived file is also released as CC0 1.0.
  - Format: mono 44.1 kHz, 16-bit WAV, 69.5 s seamless loop, -32.0 dBFS RMS, -13.4 dBFS peak.
  - Measured on a test call it plays at about -42 dBFS on the line (Vapi plays background audio roughly 10 dB under the file), and every 2.5 s stretch reaches at least about -44 dBFS. That keeps it clear of the level (about -49 dBFS for 2.5 s) at which a Twilio 3-way conference mutes a quiet participant.
- `marty-comedy-bar-v2.wav` — superseded. The same recording and processing as v3, 2 dB quieter (-34.0 dBFS RMS) and with deeper lulls; on the line it sat at about -44 dBFS, too close to the conference mute level. Kept because Vapi caches background audio by URL.
- `marty-comedy-bar-v1.wav` — superseded (it was synthesized, and over a phone it sounded like white noise). Kept because Vapi caches background audio by URL.
  - v1 was: quiet bar / comedy-club room murmur with occasional glass clinks. No music, no intelligible speech, no laughter.
  - Derived from **Cafe Murmur Loop** by Mildly Useless (CC0 1.0): https://mildlyuseless.com/res/ambience-cafe-murmur-loop
  - Glass clinks from **Glass Clink** by Mildly Useless (CC0 1.0): https://mildlyuseless.com/res/foley-glass-clink
  - Site licence page: https://mildlyuseless.com/res/license (all sounds CC0 1.0, synthesized from code, no recordings of real people)
  - Processing: the 16 s loop layered with a copy slowed by 4/3, six quiet glass clinks added, levelled for phone playback. This derived file is also released as CC0 1.0.
  - Format: mono 44.1 kHz, 16-bit WAV, 64 s seamless loop, -36.0 dBFS RMS, -17.9 dBFS peak.

### Crowd reactions (played after Marty's jokes, and from the live soundboard)

Short clips of a real audience. All are real recordings from Freesound, all CC0 1.0 (public domain dedication, free for any use, no credit required). Mono 44.1 kHz, 16-bit WAV. These derived files are also released as CC0 1.0.

Processing: trimmed and faded; rumble below 120 Hz and everything above 7 kHz removed to match the bar recording; loud peaks softened. The close-miked single sounds (the man, the woman, the clap, the coughs) also have a short synthetic room tail (about 0.4 s) added so they sound like they are in the bar rather than pasted on top. Made from Freesound's MP3 previews.

Levels (v4): whole-clip RMS from -32.5 dBFS (big laugh) to -37 dBFS (single clap), peaks below -11 dBFS. Measured on a test call with the bar loop playing (about -42 dBFS on the line) the clips land between about 3 dB (chuckle, cough) and 8 dB (big laugh) above the bar, and below Marty's voice (about -32 dBFS). The bar loop keeps playing underneath a clip: Vapi does not duck or stop the background sound while a clip plays (measured with a silent clip), so no ambience is mixed into the clips themselves. Earlier versions (v1 to v3, since deleted) were level experiments.

| File | Length | What it is | Source |
| --- | --- | --- | --- |
| `marty-crowd-big-1-v4.wav` | 2.8 s | Whole crowd laughing hard | **crowd_laughing** by isohoo: https://freesound.org/people/isohoo/sounds/503620/ |
| `marty-crowd-big-2-v4.wav` | 2.9 s | Whole crowd laughing hard (a later laugh in the same recording) | same as above |
| `marty-crowd-laugh-1-v4.wav` | 2.3 s | Comedy-show audience laughing | **live audience comedy show genuine laughter_moderate** by HowardV: https://freesound.org/people/HowardV/sounds/581528/ |
| `marty-crowd-laugh-2-v4.wav` | 2.4 s | Small crowd laughing | **Voice_Crowd_Small_Expression_Laugh_Stereo** by Nox_Sound: https://freesound.org/people/Nox_Sound/sounds/752711/ |
| `marty-crowd-laugh-3-v4.wav` | 2.4 s | Small crowd laughing at a dad joke | **Laugh 1 pun dad joke** by jayfrosting: https://freesound.org/people/jayfrosting/sounds/333403/ |
| `marty-crowd-chuckle-1-v4.wav` | 1.9 s | Short chuckle from a crowd | **AF Crowd Small Laugh_2** by mglennsound: https://freesound.org/people/mglennsound/sounds/678669/ |
| `marty-crowd-chuckle-2-v4.wav` | 1.8 s | Short chuckle from a crowd | **AF Crowd Small Laugh_3** by mglennsound: https://freesound.org/people/mglennsound/sounds/678670/ |
| `marty-crowd-chuckle-3-v4.wav` | 1.3 s | Weak chuckle | **AF Crowd Small Laugh** by mglennsound: https://freesound.org/people/mglennsound/sounds/678668/ |
| `marty-crowd-chuckle-4-v4.wav` | 2.0 s | Polite laugh | **CRWDLaff_Short Polite Laugh 03** by ShangusBurger (Shane Vincent, GameSoundCon 2024 walla): https://freesound.org/people/ShangusBurger/sounds/764289/ |
| `marty-crowd-man-1-v4.wav` | 2.6 s | One man laughing | **Man laughing various** by SPAudiobooks: https://freesound.org/people/SPAudiobooks/sounds/859265/ |
| `marty-crowd-man-2-v4.wav` | 2.0 s | One man laughing (a second laugh from the same recording) | same as above |
| `marty-crowd-woman-1-v4.wav` | 2.5 s | One woman laughing | **WOMAN LAUGH** by SamuelGremaud: https://freesound.org/people/SamuelGremaud/sounds/468514/ |
| `marty-crowd-woman-2-v4.wav` | 2.0 s | One woman laughing | **woman laughing, iMac mic** by sammyj23: https://freesound.org/people/sammyj23/sounds/857107/ |
| `marty-crowd-groan-1-v4.wav` | 2.2 s | Crowd groaning | **CRWDReac_Crowd Groan In Disagreement** by ShangusBurger: https://freesound.org/people/ShangusBurger/sounds/764321/ |
| `marty-crowd-groan-2-v4.wav` | 2.1 s | Crowd groaning (later part of the same recording) | same as above |
| `marty-crowd-clap-1-v5.wav` | 2.0 s | One person clapping a few times | **Solo Clap** by OwlStorm: https://freesound.org/people/OwlStorm/sounds/151219/ |
| `marty-crowd-cough-1-v4.wav` | 1.8 s | One man coughs | **cough-male** by klangfabrik: https://freesound.org/people/klangfabrik/sounds/692020/ |
| `marty-crowd-cough-2-v4.wav` | 1.6 s | One man coughs | **Cough** by tiptoe84: https://freesound.org/people/tiptoe84/sounds/155905/ |
