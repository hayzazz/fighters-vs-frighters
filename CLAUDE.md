# Fighters vs Frighters

Horror side-scrolling beat 'em up. HTML5 canvas and plain JavaScript, no framework, no build step: `index.html` opens by double-click. It goes to Steam later (Electron, `extras/desktop/`). `README.md` describes every system and file; read the part you need, not all of it. `extras/CHANGELOG.md` holds what changed and why. The main folder holds only the game itself; everything else (art, tools, tests, Steam, promotion, documents) is in `extras/`, and new files of that kind go there too.

## Working with the owner

- The owner is not a programmer. Write short, plain summaries of what is different in the game. No file names, no code, no list of steps, unless asked. At most one question, at the end.
- Requests come with many changes at once. The owner trusts your judgement: do them all, decide small things yourself, and say what you decided if it matters.
- The content is complete. The work now is fixing, polishing, making it faster, and promotion. Do not add content that was not asked for.
- Be careful with tokens: read parts of files, no pictures that nobody asked for.
- Say honestly what was not tested. Look at a picture of every visual change before you call it done.
- Commit when a request is finished and tested, with one plain sentence as the message. The owner pushes with GitHub Desktop ("Push origin"), and that puts the game online on the play page. Do not push unless told to.

## Words

Fighters (the player's characters). Frighters (all enemies); one that is no boss is a Frighter minion. Stat upgrade (after a wave) and perk (after a boss); never "minor perk" or "major perk". Compendium, never "Logbook". Campaign mode, Versus mode, Practice mode. No characters, names or designs that belong to somebody else.

## Look

- Cartoon pixel art, flat palettes, a dark outline 1 px wide. Keep this style.
- Natural anatomy: joints bend the way they do on a person, both hands on a two-handed weapon.
- The blur of a swinging arm or weapon: if the arm nearer to us strikes, it lies in front of head and body, never behind them; if the far arm strikes, behind him. It is see-through.
- Hands, weapons and effects never cover a face (only the see-through blur may pass over it). Nothing clips through anything: weapons, capes, hair, shields.
- An object keeps its size and look in all frames and in flight (the Baron's shield, for example).
- Letters are slightly pixelated and must stay easy to read (`extras/tools/font/make.py`).
- Backgrounds: no glowing eyes in the Fright Forest and the Creepy Cavern.

## Where things are

- `js/balance.js`: every number, stage, perk, stat upgrade. `js/skills.js`: the skill tree of every Fighter, texts and numbers. `js/versus.js`: numbers for Versus mode.
- `js/compendium.js`: names and descriptions in the Compendium. `js/guide.js`: attacks of the Fighters. `SAY` in `js/game.js`: what bosses say.
- `js/game.js`: the game. Its lines are very long: use `python3 extras/tools/find.py js/game.js "function killEnemy" 0 600` instead of grep, and never print whole lines.
- `js/save.js` save, `js/input.js` keys and controllers, `js/net.js` online play, `js/bot.js` computer opponents, `js/notes.js` notes.
- `P` is the Fighter whose turn it is in the code. With two players use `as(q, fn)` and `each(fn)`. `window.NB` is the door for tests.
- A new script needs a tag in `index.html`; the release picks it up from there.
- Texts and what they describe belong together: if a number changes, change its texts.

## Pictures

Sprites are drawn by Python from 3D models: `extras/tools/r3d/*.py` -> `extras/art/` -> `extras/tools/pack.py` -> `sprites/`. Never edit `sprites/` by hand, and commit `extras/art/` and `sprites/` together.

    python3 extras/tools/view/model.py /tmp/a.png 2 5 baron charge:*     try a pose, fast
    python3 extras/tools/r3d/build3d.py zombie                           draw the sheets of one character (not of a boss)
    python3 extras/tools/r3d/bosspix.py --anim /tmp/a.png 1 baron:toss   the bosses: Blender models, see README.md "The bosses"
    python3 extras/tools/pack.py                                         put them into the game
    python3 extras/tools/view/sprites.py /tmp/a.png 3 5 e:baron:charge:*
    python3 extras/tools/r3d/stages.py 3                                 a background, by its number
    python3 extras/tools/view/stage.py 12 /tmp/a.png
    python3 extras/tools/promo/capsules.py                               Steam pictures, into extras/promo/

To remake a character as a Blender model, read `extras/REMAKE_GUIDE.md` first: the steps, the rules the owner approved, the commands.

This needs `sh extras/tools/setup.sh` once (Python packages and a C++ compiler). It works on Linux and macOS. On Windows, tell the owner to start a Cloud session for work on pictures: it is Linux.

## Tests

    node --check js/game.js
    python3 extras/tests/menus.py                 menus, Compendium, abandoned campaign
    python3 extras/tests/lesson.py                the tutorial from beginning to end, the offer and skipping it
    python3 extras/tests/skills.py                every skill of every Fighter and the tree (or: extras/tests/skills.py john tree)
    python3 extras/tests/dashjump.py              dash jump and dash jump attack of every Fighter, campaign and Versus
    python3 extras/tests/fourth.py                the fourth Frighter minion of every stage, the mix of the waves
    python3 extras/tests/soak.py castle grave     every Fighter in these stages, must end with 0 crashes
    python3 extras/tests/build.py                 builds extras/release/ and starts it, computer and phone
    npx eslint -c extras/tests/eslint.config.js js        needs: npm install --no-save eslint@9 globals@15

Run the first two after every change to the code, soak for the stages that a change touches, and build before a push. If Python is missing on this computer, say so and test in the preview instead.

The owner has tested a real PS5 controller. Never tested so far: a real Xbox or Steam controller, the packaged Steam build, online play since version 73.

## Notes from the owner

In the game, with the cheat code DEV, F2 writes a note with a picture and everything that was going on. They are downloaded as `notes-<date>.html`, and you get the file or find it in the project folder. `python3 extras/tools/notes.py <file>` makes `extras/notes/<date>/notes.md` and pictures of it. Work through the list, look at each picture, and tick off what is done. Without Python: the notes stand as JSON in the last script tag of the file.

The owner may also give back a Word document with all texts of the game. Every row has a number, `extras/tools/text/texts.json` says where that text lives and how it read when the document was made. Put only the differences into the game. If a number in a text was changed, change the value in the game too.

## A new version

Versions are written 0.1.87, 0.1.88, 0.1.89 and so on, in the game and in chat with the owner. Raise the last number of `GAME_VERSION` in `js/game.js` (it stands in the bottom right corner of the main menu), write what changed at the top of `extras/CHANGELOG.md`, keep `README.md` true. A push to `main` starts `.github/workflows/play.yml`, which builds the release and puts it on the public play page. Never write passwords, tokens or keys into a file.
