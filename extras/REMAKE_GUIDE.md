# Remaking a character: 3D model in Blender -> 2D sprite

How the 17 bosses (0.1.140) and the Cosmic Commander were made, and how to do the same for any other character. The first part is for the owner, the second for whoever does the work.

## For the owner: how to ask

Start a session and write something like:

> Read extras/REMAKE_GUIDE.md. Remake **the Zombie and the Werewolf** with this pipeline. Show me the looks first.

It goes in two rounds, so that nothing is animated before you like it:

1. **Looks.** You get one picture per character: the sprite of now, the 3D model, the new sprite, and one pose in action. Say what to change, as often as you like.
2. **Animation.** After your "yes", every move is drawn, checked picture by picture, put into the game and tested there.

What helps to know at the start:

- Which characters, and is anything about them fixed (colours, weapon, a detail you love)?
- As tall as now, or taller? (For the bosses: as tall as on the comparison picture, and the area that can be hit follows.)
- Does he throw, drop or lose something? It is made from the same model, so that it looks the same in the hand and in the air.
- Does he change during the fight (a second phase)? That needs pictures of its own.

One character at a time or a few together is best. Frighter minions are simpler than bosses. **Fighters are the largest job**: many more moves each, skins, and weapons that change colour. Try one Fighter before asking for all twelve.

## The rules (approved by the owner)

Looks

- Cartoon pixel art, flat colours, dark outline 1 px wide. It must read as a 2D drawing, not as a 3D render.
- The head is larger than natural, as large as on the old sprite (`HEAD`).
- No designs that belong to somebody else.

Movement

- Joints bend as on a person. Thumbs sit on the inner side of the hand. Both hands on a two-handed weapon.
- The same rows and the same number of pictures as the old sheet, and the hit on the same picture, or the game's timing breaks.
- Nothing clips through anything. A hand that holds something lies on its surface or closes around it, never inside it.
- Hands, weapons and thrown things do not cover the face.

Blurs of a swinging arm or weapon

- **The arm nearer to us strikes: the blur is in front of head and body.** Only the striking arm and its weapon are in front of the blur. It is see-through, so the face stays readable.
- The far arm strikes: the blur is behind him.
- He spins: in front or behind, wherever the blade is at that moment.
- This happens by itself: `trails()` in `bosses3d.py` and `aliens3d.py` decides the side, `blur()` in `alienpix.py` draws it. A new point that leaves a blur needs its name in `NEAR` if it belongs to the near arm; a character with very thick arms a number in `THICK`.

Attacks

- What leaves him starts exactly where his hand, mouth or weapon is (the Witch's acid, the Baron's shield). A thrown thing has the same size and look as in the hand.
- The body that can be hit and the reach of a blow follow the new pictures (`INFO`).

## For whoever does the work

Everything is in `extras/tools/r3d/`.

| File | What it is |
| --- | --- |
| `bosses3d.py`, `_b`, `_c`, `_d` | the models, one function per character |
| `bosses3d_e.py` | what they throw and drop |
| `bossanim.py` | every move, one function per character |
| `bossrows.py` | names, canvas, head size, colours, rows, hitboxes (`INFO`), thrown things (`PROPS`) |
| `bosskit.py`, `alienkit.py` | the building blocks: body, arms, hands (`paw`, `fist`), cloth, chains; the skeleton (`Rig`) and key poses (`keys`) |
| `bosspix.py`, `alienpix.py` | from the render to pixels, the blurs, the sheets |
| `see.sh`, `put.sh` | the two commands below |

Needs Linux (Ubuntu in WSL is enough), `sh extras/tools/setup.sh`, and Blender 4.5 in `~/blender`. The renders stay in `~/fvf-bosses`. No cache of them is in the project: after a new installation every picture has to be rendered again before a sheet can be written.

    bash extras/tools/r3d/see.sh --sheet <folder> witch             round 1: now, model, sprite, in action
    bash extras/tools/r3d/see.sh --anim /tmp/a.png 2 witch:pour     draw a move and look at it
    bash extras/tools/r3d/see.sh --anim /tmp/a.png 3 jack:swing:3,4 only some of its pictures, larger
    bash extras/tools/r3d/put.sh witch jack                         sheets into extras/art, then pack.py
    bash extras/tools/r3d/put.sh p_shield                           the same for a thrown thing

`FAST=1` in front of it = a quick rough look, `FILL=1` = only what is missing, `PROCS=4` = fewer at once, `--old` = look at the renders that are there. `TRAILS=1` = only work out the blurs again, without new renders (seconds instead of minutes; do not pass it to `see.sh --anim`, which deletes old renders first: call `render()` of `bosspix.py`).

Step by step:

1. Look at the old sheet: its rows, number of pictures, height, and what the game expects of every picture (`enemyFrame` and its neighbours in `js/game.js`).
2. Add the character to `bossrows.py` (name, canvas, head, colours, rows) and write the model. Two poses, `stand` and `show`. Show them to the owner and wait for the yes.
3. Write the moves in `bossanim.py`. `stand`, `walk`, `talk`, `swing`, `die_back`, `die_front` are ready-made for somebody on two legs.
4. Draw each move and look at every picture, enlarged: joints, hands, clipping, face free, feet on the ground.
5. If he throws or drops something, build it as a prop (`p_...`) from the same function as the thing in his hand.
6. Write the sheets, then set `INFO` (body and reach) and, with `--marks`, the points where his attacks start in `js/game.js`.
7. Look at him in a real fight, in his entrance, and in the Compendium.
8. Take him out of the older program, so that it cannot overwrite the new sheet (`build3d.py` skips everybody in `INFO` of `bossrows.py`).
9. Tests as in `CLAUDE.md`: `menus.py`, `lesson.py`, `soak.py` for his stage, `build.py`. Commit `extras/art/` and `sprites/` together.

Learned the hard way:

- Do not run a browser test while Blender draws with all cores: memory runs out and the test page crashes. Write sheets one after another.
- A weapon a hand holds is placed first, and the hand goes to it, not the other way round (see the Giant's coffin: `cof` and `r.press` in `bosses3d.py`).
- A model that looks right in `stand` can still clip in a deep crouch or with an arm above the head: always look at those two.

## Fighters

All twelve are done (not their Variants). The steps, for the Variants or a new Fighter:

1. Model in `heroes3d.py`, look approved by the owner.
2. Rows of the old sheet (`extras/art/fighters/<name>.json`) into `FROWS`, blows that leave a blur into `FTRAIL` (`fighterrows.py`).
3. `heropose.py` takes the joints out of the older poses; `joints()` in `heroes3d.py` puts the model on them, `wield()` (John) or `carry()` (the others, table `WEP`) the weapon. `legrings()` opens a coat in front of a raised knee; a broad blade is turned away from the face in `carry()`. Hands that land on a face: `SHIFT`.
4. Drafts with `FAST=1 POOL=6 see.sh --anim`, then once in full. At most 8 pictures at a time (about 0.5 GB each).
5. Add the name in `put.sh`, run it, then the tests. Thrown weapons must look like the one in the hand (`fx3d.py`).

### The Fighter pipeline, exactly

What the owner approved for the twelve Fighters, and what "the Fighter pipeline" means when the owner asks for it:

- **Model:** Blender, many polygons, separate locks of hair, real folds and seams, one function per character in `heroes3d.py`. Proportions of the OLD sprites (large head, `HEAD`; broad chest), never thinner.
- **Pixels:** `oldpix.py`, the method of all older sprites: three flat shades per colour, dark outer outline 1 px, softer inner lines, the same pixel size as now. Not the pixel step of the bosses.
- **Face:** stamped pixel by pixel from the old sprite (`FFACE`), nose and eyes clear; a tilted or sleeping head keeps the face of the model.
- **Moves:** the older poses, picture for picture (`heropose.py`), same rows, number of pictures and speed, so nothing in the game changes.
- **Order:** 1. design only (stand and one action pose) beside the old sprite, the owner says yes; 2. drafts with `FAST=1`, every row compared with the old sheet; 3. full quality; 4. sheets, `pack.py`, tests, pictures in a real fight; 5. moving pictures for the owner.
- **Look at in every draft:** face free of hands and weapons, boots and knees outside the coat, both hands on a two-handed weapon, the blur on the right side, nothing through anything, thrown things the same as in the hand.
- **Speed:** render and make the sheets in two queues next to each other (6 Blender + 3 pixel workers), each with `timeout`; `--anim` in full quality does the pixel step twice, so use it only for drafts. About 50 pictures a minute.
