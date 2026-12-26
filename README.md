# Vela

A TV interface with family profiles, screen time, rewards and 18 looks. It runs in three ways:

- **Preview:** `index.html` on its own, with a sample family saved in one browser. `python studio/pack.py` builds `dist/`.
- **With accounts and sync:** the same page served by `server/server.js`.
- **On a TV:** the Android app in `android/`, which opens and limits the TV's real apps.

## Run it with accounts

Needs Node 24 or newer and Postgres 15 or newer installed (it uses its own private database in `server/data/pg`, never yours).

    npm install
    npm start

- Parent: http://localhost:8770/
- TV: http://localhost:8770/tv

Create an account, add a child, then open the TV page and enter its code under Family account > Add a TV.
Both pages can be open in the same browser. Run the checks with `npm test`.

## The Android TV app

Needs Android 8 or newer. In PowerShell, from the `android` folder:

    $env:JAVA_HOME = "C:\Program Files\Android\Android Studio\jbr"
    .\gradlew.bat --offline assembleDebug

The app lands in `android/app/build/outputs/apk/debug/app-debug.apk` and uses the live site, https://vela-family-tv.vercel.app.
To use the server on this computer from an emulator instead, add `"-PvelaServer=http://10.0.2.2:8770"`.

If Gradle says "Unable to establish loopback connection", set this first and use a folder that exists:
`$env:JAVA_TOOL_OPTIONS = '"-Djdk.net.unixdomain.tmpdir=C:/Users/Public"'`

**On a real TV, at home, for testing only** (not yet tried on a real TV). Use this computer's address on your Wi-Fi:

    # terminal 1, from the main folder
    $env:HOST = "0.0.0.0"; npm start
    # terminal 2, from the android folder
    .\gradlew.bat --offline assembleDebug "-PvelaServer=http://192.168.1.20:8770"
    adb connect <TV address>
    adb install -r app/build/outputs/apk/debug/app-debug.apk

This sends passwords over your Wi-Fi without encryption, so use a throwaway account. Release builds insist on https.

Then link the TV, and turn on **Parents > Settings > This TV > App protection**.

- `MainActivity` shows the interface. It is packed inside the app, so it starts without internet.
- `GuardService` sees which app is open, counts time, and closes apps that are not allowed. `Policy` holds the rules;
  `app/src/test/PolicyTest.java` checks them and says how to run it.
- After the TV sleeps or restarts, someone has to choose who is watching. Parents need the PIN.
- Limits: some Google TV models do not let another app replace the home screen. Casting is received by the TV's own
  Google Cast. Time in picture-in-picture is not counted. Until protection is on, only Vela's own screens are limited.

## Online: Vercel and Neon

Live at https://vela-family-tv.vercel.app (Vercel project `vela-family-tv`). By invitation: the code is in `deploy/invite-code.txt`.

`vercel.json` sends every page and request to `api/index.js`, in Frankfurt (`fra1`). Pictures and scripts come from Vercel's network.
The Neon database is in Frankfurt (`aws-eu-central-1`) too. Keep the two close.

Settings in the Vercel project:

- `DATABASE_URL`: Neon's **pooled** connection address. Added for you when Neon is connected from Vercel's Storage page.
- `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` (optional): turn on the Google Photos button. In Google Cloud: enable **Google Photos Picker API**, set up the consent screen with the scope `photospicker.mediaitems.readonly`, create an OAuth client of type **Web application**, and add the site's address with a final `/` as its redirect URI. Google must review the app before the public can use it; until then only the test users you list can.
- `HAVEN_URL` (optional): the address of Haven, such as `https://haven.example`. Turns on the family board and earned TV time. Haven must have its Screens feature first.
- `VELA_KEY` (optional, with Haven): a long random secret that keeps each family's Haven connection unreadable in the database. Without it, one is made from `DATABASE_URL`, and changing that address means families connect again.
- `VELA_INVITE`: the code people need to create an account. Without it nobody can join. `VELA_SIGNUP=open` lets anyone.

To release a change, run `vercel deploy --prod` from the main folder. `server/build.js` creates missing tables on each release.
`.vercelignore` keeps local databases, codes and the TV app on this computer.

- Screens ask for news every 4 seconds while a child is using the TV or a parent is using their phone, less often
  otherwise, and not at all while hidden or asleep. That is what uses up plan allowances.
- Vercel's free plan is for personal projects. A paid service needs Pro.

## Haven: the family board and earned time

Haven is where a family runs its home. Connected, the TV gets a **Family** page (sticky notes, calendar, shopping, rewards), a row on
the home screen, chores and treats under **My time**, and approvals for parents. In Haven: Settings > Screens > Make a code.
In Vela on a phone: Account > Haven, type the code, then say who each profile is.

- Only the server talks to Haven, and only to `HAVEN_URL`. `server/haven.js` fetches the board about once a minute, every 15 seconds
  while someone looks at it, and at once after anything done here. The last board stays on screen if Haven is away.
- Haven decides what each person may do. Without the PIN, a TV acts only on a person's own notes, notes for anyone, the shopping
  list, and a child asking for a treat.
- Haven lists how many minutes each decision gives in all. Vela remembers what it gave and adds only the difference, so nothing
  counts twice, and a chore that is reopened takes its minutes back the same day.
- To try both on one computer, start Haven locally and run Vela with `HAVEN_URL=http://localhost:3000`.

## What children watch

Parents get a **Watching** page: a history for each child, blocking, and tags and comments between parents.

- **Where titles come from.** Apps tell Android what they are playing. `Titles.java` reads it, which needs Android's "notification access"
  as well as app protection (`GuardService.java`). Vela is sent no notifications. An app that shares no title is listed by name and time only.
- **Blocking** goes by title, channel or a word in the title (`ruling()` in `app/shared.js`, mirrored in `Policy.java`; keep them alike). The most
  exact rule wins, so one good video can be allowed from a blocked channel. The TV knows the rules without internet, pauses the video and
  returns to Vela. It cannot hide the video in the app's own menus.
- **Privacy.** Only children's profiles are recorded, only parents can read it (`server/watch.js`), entries go after 30 days, and a parent can
  turn it off or delete it.
- Some TVs have no settings page for notification access. From a computer: `adb shell cmd notification allow_listener tv.vela.app/tv.vela.app.Titles`.

## Play: learning and family games

28 games made for a remote control, in `app/games.js`, with their words in `app/words.js`, the lessons (arithmetic, letters, spelling, reading, naming things) in `app/lessons.js`, and four more in `app/making.js`. They run on the TV and need no internet, except Close Up, which shows paintings from the frame's collection.

- **Learn:** Count On, Spell It, Perfect Pairs, What Comes Next, Tell the Time, Robot Path, Big World, Odd One Out, Play It Back, Corner Shop, Spelling Bee, Turn the Pieces. Five levels or more each, which go up after three stars and down after none.
- **Make and create:** Colouring Book, Dress Up, Paint Box. No levels, no scores, no wrong answers. What a person makes is kept on that TV.
- **Play together:** Slides and Ladders, Freeze Dance, Know Me Best, Name Five, Story Time, Quiz Night, Act It Out, Four in a Row, Close Up, Table Talk.

Parents choose for each child, under Play: whether games are allowed, whether learning or family games leave screen time alone (both use it at first), and the minutes three finished learning rounds earn, once a day. The server counts the rounds and gives the minutes; a TV only reports a finished round.

**Lessons.** Count On has 12 levels, from counting to five up to missing numbers. A new level is first shown with real things (putting together, taking away, filling a ten, hopping along a number line, tens and ones, equal groups, fair shares, parts of a whole), then the child does it with the remote, then answers. A second mistake, or "Show me", plays the demonstration again with the same numbers. Letter Land, Spell It, Read It and What Is It? have 5, 8, 8 and 6 levels.

**Spelling Bee** says a word and a sentence with it, and shows one dash for each letter. In the first two levels each letter is checked at once; after that the whole word is. **Turn the Pieces** never moves a piece, only turns it; a piece that looks the same every way round, such as plain sky, is never counted as wrong. **Dress Up** has a woman and a man to dress, and 95 things to wear or choose. Each was drawn by itself on its own person, in the same eight steps of a walk, so an outfit is a pile of pictures, joined into one strip while the curtains are closed; on the catwalk the TV only moves that strip.

**Age and level.** A parent sets each child's age under Play. It chooses the level a game starts at, how many choices there are, whether things are read aloud at first, and which games come first. After that each game moves up after three stars and down after none. Without an age, the child's age rating stands in for it.

**Scores.** Right answers earn points, more at higher levels and for several in a row. The record keeps each person's best score and games won (`best` in the family record), the same on every TV; guests play without one. Each game shows its three best, and the Play page the family records.

**Voices and music.** Nothing is spoken by the TV's own voice unless a recording cannot be loaded. `lines()` in `app/lessons.js` lists every sentence; `studio/voice.py` records them with [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) (an open voice model, Apache 2.0; British voices), and `studio/music.py` makes the music and effects from plain waves. After changing words, run `python studio/voice.py record 0 1` and then `python studio/voice.py pack`; only new sentences are recorded. A test fails if a sentence has no recording. The names of the family are shown, never spoken.

Pictures: `node studio/play.cjs <folder> [names]` draws them, `python studio/play.py <folder>` packs them into `img/`. `node studio/dress.cjs` draws the catwalk and the covers of three games in `app/making.js`. The people and clothes of Dress Up are made in Blender: in `studio/film`, `bash go.sh wear.py make w` (and `m`) builds each person with all their clothes, `bash go.sh wear.py draw w <folder>` draws them, and `python studio/film/wearpack.py <folder of w> <folder of m>` packs them into `img/` with the cover. `studio/try.html?id=bee&age=6&l=2`, opened through `studio/serve.py`, starts one game by itself.

**Shows on a child's home.** Most apps give no age rating. A child sees listings from children's apps, listings rated for young children, and ones a parent marked as fine. "Also show what has no age rating" (under What they watch, off at first) adds the rest from apps the child may open. Blocked shows, channels and words are never shown. YouTube Kids on TVs was retired: its picks open the same video in YouTube, and are shown only if the child may use YouTube.

## Bible stories: four animated films

The Creation, Noah's Ark, David and Goliath, and The First Christmas. Each is a film of about two minutes with captions, then three lesson pages, a verse to say
together, questions for the child's age, something to try and something to talk about. They have a row on the home screen and a section under Play.
God is never shown as a person, only as light and in the words of the story.

Parents choose for each child, under Play: whether Bible stories are shown, and whether they leave screen time alone (they use it at first). A story whose questions are
answered counts as a round of learning. `learnt` in the record keeps how often each was watched and its stars; `TALES` in `app/shared.js` lists the stories.

TV chips are too weak to draw scenes like these live, so they are drawn on a computer and played as video:

- `app/stories.js` plays a story. `app/tales.js` holds its words, captions, lessons and questions, and is made from `studio/film/stories.json`.
- `film/tv/*.mp4` (1080p) is packed into the TV app. `film/*.mp4` (720p, smaller) goes to the website. **Films are not in git**: they are too large. A copy
  of this project without them still works, and says that the film did not start.
- `studio/film` makes everything: `setup.py` and `fetch.sh` get the tools, `people.py`, `beasts.py` and `props.py` build the cast, `rig.py` moves it, `sets.py` builds places,
  one file for each story directs its scenes, `say.py` records the voices and `score.py` composes the music and sounds.

To make a film again: `bash studio/film/render.sh noah` draws it (about an hour with an RTX 3070), then `python studio/film/pack.py film noah` joins it and saves its pictures.
After changing the words: `say.py`, then `python studio/film/pack.py words`.

People are built with MPFB and MakeHuman's CC0 assets, places use CC0 textures and models from Poly Haven, and voices are Kokoro (Apache 2.0). Animals, clothes, music and
sounds are made here. Verses are from the World English Bible, which is in the public domain; in 1 Samuel 17:47 "the Lord" stands for its "Yahweh".

## The phone app

The website installs as an app: on Android, **Install** under Account; on iPhone, Safari's Share > Add to Home Screen, which iPhones
also require before they allow notifications. The TV page does not install.

- `app/vela.webmanifest` and the icons (`python studio/icons.py` draws them) make it installable. `app/sw.js` shows notifications,
  answers from their buttons and shows a page when there is no connection. It keeps no family data.
- `server/push.js` sends notifications by the Web Push standard, locked so that the company carrying them cannot read them. Its key pair
  is made once and kept in the `secrets` table: if it is lost, phones must turn notifications off and on again.
- Each phone chooses what it hears: requests, finished tasks, comments, app protection going off, and blocked videos.

## How it works

- `app/shared.js` holds the family record and every way it can change. The server and the interface both use it.
- `app/live.js` connects the interface: sign-in, pairing, live updates, offline catch-up.
- `server/server.js` handles accounts and requests; `server/db.js` keeps them in Postgres. Never share or commit `DATABASE_URL`.
- Devices send small changes, not whole records, so two TVs cannot overwrite each other.
- The server checks the parent PIN. Until it is entered, a TV can only count time, ask, report a finished task and change looks.

## Before real families use it

- Keep it invitation-only until the rest of this list is done.
- Add email: confirming addresses and resetting forgotten passwords. There is no reset today.
- Choose a Neon plan with enough restore history; the free one reaches back up to 6 hours.
- Get legal advice on children's data (COPPA, GDPR and similar) and write a privacy policy.
- Billing is not connected. Every account is on the draft Family plan.
- The Android app needs the Play Store's accessibility declaration for parental controls, and a signing key.

## The TV's home screen

- Apps are ordered by how often each profile opens them in Vela. Uses count for less as they get older.
- "Keep watching" and the rows named after apps come from Android TV's shared listing (`Shows.java`). A parent agrees once on the TV. It stays on the TV and is never sent to the account server. Apps decide what they put there, and some put nothing.
- Children see only apps a parent allowed, and only items marked as suitable for young children.
- Every app is shown by its own logo, drawn as a solid object from the artwork inside the installed app (`Logo.java`). Nothing is downloaded or bundled. An icon that is a picture and not a logo becomes a rounded block.
- A profile can have a photo. The phone cuts it to a 480-pixel square before sending it. The server keeps it in the `photos` table and only serves it to that family's devices.
- The photo frame starts when the TV is idle. A family can keep 100 photos, resized to at most 1920 by 1440 on the phone, in the `frames` table. The settings are in the family record under `home`; `server/google.js` copies photos picked in Google Photos and then gives its access back.
- `app/frame.js` draws the frame: 13 layouts and a mix of them, 12 transitions, the slow movement, and 33 picture frames, each drawn as one small SVG. The TV, its screen saver and the live preview in the settings share it. Slides are painted once and then only moved or faded, which a TV can do smoothly. A new layout, transition or movement also needs its name in `HOMES` in `app/shared.js`; a test checks that.
- `FrameDream.java` is the same frame as the TV's screen saver, for when another app is left idle. It has to be chosen once in the TV's settings.
- On the TV the page has the class `lite`: no blur, no endless motion, only moves and fades. `put()` in `index.html` changes just the parts that differ, so a sync does not make the screen blink. Keep new effects out of `lite`.
- Painting is what a TV's graphics chip is slowest at, so nothing on the home screen is painted twice. Each card is its own layer, and `app/paint.js` prepares the wallpaper and the big pictures in the background (black bars cut off, fades and veil painted in). If you change `.scn.wall::after` or a look's veil, change `paint.js` too. Measure on a real TV: an emulator does not show this.
- The website has one page per subject (`over`, `parents`, `frame`, `look`, `tvs`, `acct` in `index.html`), with the class `site` on the body. The TV keeps its own menu.
- `app/art.js` lists the photo frame's art: public-domain (CC0) works from the Cleveland Museum of Art, each looked at before it was added. `/api/art` fetches only works on that list. Online, Vercel makes copies in two sizes (`images` in `vercel.json`).
- Update the server before the TV app: an older server refuses settings it does not know.
