"""The remade bosses: their names, the size of their canvas (width, height, where they stand) and their colours."""
NAMES = dict(zombie_boss='The Grave Giant', pharaoh_boss='The Cursed Pharaoh', werewolf_boss='The Alpha Wolf', vampire_boss='The Count', frank='The Professor\u2019s Monster', jack='Jack the Reaper', shinigami='The Shinigami', abyss_boss='The Drowned Dreamer', dragon_boss='The Infernal Drake', god='The Fallen Deity', witch='The Swamp Witch', baron='The Betrayed Baron', doll='The Possessed Doll', gargoyle='The Gargoyle', reaper='Death', murderer='The Masked Murderer', lurker='The Swamp Lurker')
CAN = {n: (460, 340, 230, 290) for n in NAMES}; CAN['dragon_boss'] = CAN['god'] = (640, 480, 320, 410)
CAN['frankhand'] = (200, 170, 100, 120); CAN['dollarm'] = (300, 200, 150, 160); CAN['doll2'] = (560, 400, 280, 350)
# how much larger than natural the head is, so that it is as large as on the old sprites
HEAD = dict(zombie_boss=1.35, pharaoh_boss=1.5, werewolf_boss=1.38, vampire_boss=1.55, frank=1.32, jack=1.1, shinigami=1.35, abyss_boss=1.5, dragon_boss=1.25, god=1.3, witch=1.3, baron=1.55, doll=1.16, doll2=1.16, gargoyle=1.25, reaper=1.35, murderer=1.38, lurker=1.35)
COL = dict(
    # everybody
    socket='#221a26', bone='#e6dcc0', bone2='#b8a888', blood='#8c1c28', gold='#d8a23c', gold2='#9a6a24', steel='#b4bcc8', steel2='#747e90', iron='#5c6070', blade='#d4dce8', leather='#5a3c2a', leather2='#3a2820', rope='#a88c58', red='#ff4630', white='#fff6e0', black='#1e1a26', black2='#34303e', mouthd='#4a1420', gem='#e0203c',
    # Grave Giant
    zskin='#78a860', zskin2='#4e7448', zcoat='#a03034', zcoat2='#641c28', zshirt='#a89c84', ztrous='#3a3a4a', wood='#90643a', wood2='#644228', brain='#e48ca0', brain2='#a84c68', ooze='#b0e83c', stone='#90949c', stone2='#62666e', moss='#6c8c3c',
    # Pharaoh
    wrap='#c8b48c', wrap2='#94805c', lapis='#5a36b0', lapis2='#38207c', mummy='#7c6c50', mummy2='#4a3c30', sun='#ff7a28', curse='#ff5cf0', jackal='#2c2838',
    # Alpha Wolf
    fur='#6c6a84', fur2='#4a475e', fur3='#a09cb4', wskin='#54485a', wnose='#201a24', wear='#a04850', cloth='#5c4a3c', scar='#c08890',
    # Count
    pale='#e0dce8', pale2='#a098b4', vcoat='#a01c34', vcoat2='#5c1024', vcape='#2a2234', vlining='#c0203c', vhair='#c4c4d6', vest='#3a2c44', wingm='#4a2a5a',
    # Monster
    fgreen='#64a070', fgreen2='#3e6c50', fpale='#d4a888', fpurp='#8c84ac', fcoat='#44587c', fcoat2='#2c3a58', fshirt='#8c8068', fhair='#26242f', copper='#c87840', spark='#9cf0ff', stitch='#241c24', volt='#e8f06c',
    # Jack
    pump='#f08020', pump2='#b04c14', stem='#7c8c48', bark='#7a5434', bark2='#50341f', ember='#ffb030', emberd='#ff6a18', sack='#a08858', sack2='#6c5838', straw='#dcb850',
    # Shinigami
    hair='#2a2a40', kimono='#26222e', kimono2='#3c3648', obi='#b02030', mask='#f0ece4', maskr='#c81c2c', amber='#ffc030', ghosth='#c4c8dc', paper='#e8dcb8',
    # Drowned Dreamer
    sea='#3c9080', sea2='#246058', sea3='#84c8a8', seab='#a8c49c', seaw='#1e4454', dream='#ffd84c', barn='#c8c0a8', coral='#e07068', weed='#5c7c30', bio='#5cffe0',
    # Infernal Drake
    drake='#8c2a2c', drake2='#561820', dbelly='#d87030', dhorn='#4a4048', lava='#ffa028', lavah='#ffe070', dwing='#a02a28', claw2='#e8dcc0',
    # Fallen Deity
    gods='#8ca8bc', gods2='#5c7890', wrath='#ff3a2c', beard='#e8e8f0', beard2='#b4b6c8', toga='#4a4658', toga2='#322e40', marble='#c8ccd4',
    tunic='#2c2a38', tgold='#e8b838',
    # Swamp Witch
    hag='#84b050', hag2='#547838', robe='#5a3884', robe2='#3a2258', hat='#48306c', ghair='#a8a8a0', broom='#d0a448', bwood='#7c5430', shroom='#d84838', glassg='#7cf060', glassb='#58c8ff', lamp='#ffc848', dspell='#c070ff',
    # Betrayed Baron
    plate_='#c0c8d4', plated='#8088a0', bcape='#243a78', bcape2='#16244c', bskin='#dcd8e4', bskin2='#9c98b0', bhair='#2c2a3c', ice='#78d0ff', silver='#d8dce4',
    # Gargoyle, Death, Masked Murderer, Swamp Lurker
    gstone='#9a9eac', gstone2='#6a6e80', gwing='#565c70', gcrack='#2e303c', rcloak='#3a3450', rcloak2='#4c4568', rlining='#1c1826', dwood_='#5c3c30', glassw='#b8c8d8', mskin='#c89478', mtrous='#4c424c', apron='#7a5038', tmask='#94602c', tmask2='#5c3818', lsk='#3c8848', lsk2='#245c38', lbel='#a8a85c', lbel2='#7c7c40', lfin='#78b860', lily='#4c9040', lpink='#e890b8',
    # Possessed Doll
    porc='#e8d6c6', porc2='#b09884', blush='#f0988c', dcoat='#2c54b8', dcoat2='#1a3274', dhair='#2c2430', lips='#c82830', dshirt='#e8e4ec', pegs='#c89058', hex='#b060ff', hexd='#7434c0', swordg='#ffd860', dtrous='#22284c')
# the rows of the sheets, as they were before the remake: name, pictures, pictures per second, goes round
ROWS = dict(
    zombie_boss=[['stand', 6, 6, True], ['walk', 8, 11, True], ['swing', 6, 10, False], ['slam', 6, 8, False], ['drop', 3, 6, False], ['bone', 8, 8, False], ['death', 8, 10, False], ['talk', 6, 11, True]],
    pharaoh_boss=[['stand', 6, 6, True], ['walk', 8, 11, True], ['cast', 6, 8, False], ['summon', 5, 6, False], ['raise', 6, 6, False], ['point', 6, 8, False], ['death', 8, 10, False], ['talk', 6, 11, True]],
    werewolf_boss=[['stand', 6, 6, True], ['walk', 8, 15, True], ['pounce', 5, 8, False], ['howl', 6, 6, False], ['swing', 6, 10, False], ['leap', 6, 8, False], ['blast', 7, 8, False], ['death', 8, 10, False]],
    vampire_boss=[['stand', 6, 6, True], ['walk', 8, 11, True], ['jump', 3, 6, False], ['suck', 4, 8, True], ['summon', 5, 6, False], ['swing', 6, 10, False], ['laugh', 6, 9, False], ['death', 8, 10, False], ['talk', 6, 11, True]],
    frank=[['stand', 8, 7, True], ['walk', 12, 10, True], ['swing', 12, 14, False], ['brace', 6, 8, False], ['charge', 8, 17, True], ['rip', 15, 10, False], ['talk', 8, 10, True], ['death', 12, 12, False], ['stand_h', 8, 7, True], ['walk_h', 12, 10, True], ['swing_h', 12, 14, False], ['brace_h', 6, 8, False], ['charge_h', 8, 17, True], ['death_h', 12, 12, False]],
    frankhand=[['stand', 6, 8, True], ['walk', 8, 22, True], ['jump', 6, 10, False], ['hold', 6, 12, True], ['death', 10, 14, False], ['drained', 4, 8, True]],
    jack=[['stand', 6, 6, True], ['walk', 8, 9, True], ['swing', 6, 10, False], ['reach', 5, 8, False], ['bomb', 6, 8, False], ['claws', 4, 8, False], ['sweep', 8, 16, True], ['death', 8, 10, False], ['talk', 6, 11, True]],
    shinigami=[['stand', 8, 7, True], ['walk', 12, 12, True], ['swing', 11, 14, False], ['ready', 6, 10, False], ['flurry', 8, 18, True], ['whirl', 12, 26, True], ['toss', 6, 9, False], ['rain', 8, 9, True], ['climb', 14, 8, False], ['talk', 8, 11, True], ['death', 12, 12, False]],
    abyss_boss=[['stand', 6, 6, True], ['walk', 8, 9, True], ['swing', 6, 10, False], ['range', 5, 7, False], ['slam', 6, 8, False], ['rain', 6, 8, False], ['death', 8, 10, False], ['talk', 6, 11, True]],
    dragon_boss=[['stand', 6, 6, True], ['walk', 8, 9, True], ['jump', 7, 8, False], ['range', 8, 8, False], ['swing', 9, 12, False], ['stomp', 9, 10, False], ['roar', 4, 8, False], ['aim0', 6, 10, True], ['aim1', 6, 10, True], ['aim2', 6, 10, True], ['aim3', 6, 10, True], ['aim4', 6, 10, True], ['aim5', 6, 10, True], ['aim6', 6, 10, True], ['aim7', 6, 10, True], ['aim8', 6, 10, True], ['death', 8, 10, False], ['talk', 6, 11, True]],
    god=[['stand', 6, 5, True], ['walk', 8, 7, True], ['swing', 6, 10, False], ['swing2', 6, 10, False], ['call', 6, 10, False], ['bolt', 8, 10, False], ['fury', 6, 10, False], ['lift', 6, 8, False], ['land', 4, 8, False], ['death', 8, 10, False], ['talk', 6, 11, True]],
    witch=[['stand', 8, 8, True], ['walk', 8, 10, True], ['laugh', 8, 10, True], ['talk', 8, 10, True], ['throw', 9, 12, False], ['dive', 6, 12, True], ['pour', 8, 8, False], ['cast', 8, 9, False], ['death', 12, 12, False]],
    baron=[['stand', 8, 6, True], ['walk', 12, 11, True], ['talk', 8, 9, True], ['swing', 11, 15, False], ['charge', 8, 14, True], ['gold', 11, 12, False], ['toss', 9, 12, False], ['stand_n', 8, 6, True], ['walk_n', 12, 11, True], ['swing_n', 11, 15, False], ['charge_n', 8, 14, True], ['gold_n', 11, 12, False], ['death', 12, 12, False]],
    doll=[['stand', 8, 8, True], ['walk', 12, 12, True], ['laugh', 8, 11, True], ['swing', 11, 15, False], ['gas', 10, 12, False], ['grab', 12, 10, False], ['turn', 8, 9, False], ['death', 12, 12, False]],
    doll2=[['stand', 10, 9, True], ['laugh', 8, 11, True], ['cast', 8, 12, False], ['gas', 10, 12, False], ['death', 12, 12, False]],
    dollarm=[['float', 8, 8, True], ['aim', 4, 8, True], ['fist', 4, 14, True], ['slap', 4, 12, False], ['lie', 1, 6, False]],
    gargoyle=[['stand', 8, 6, True], ['fly', 8, 10, True], ['walk', 8, 11, True], ['swoop', 6, 9, False], ['rock', 6, 8, False], ['land', 6, 12, False], ['roar', 8, 12, True], ['stone', 7, 9, False], ['death', 12, 12, False]],
    reaper=[['stand', 8, 7, True], ['walk', 12, 12, True], ['swing', 11, 14, False], ['throw', 11, 12, False], ['call', 8, 9, True], ['raise', 6, 12, False], ['whirl', 12, 26, True], ['death', 12, 12, False], ['talk', 8, 11, True]],
    murderer=[['stand', 8, 6, True], ['walk', 12, 11, True], ['swing', 11, 16, False], ['swing2', 11, 16, False], ['swing3', 11, 14, False], ['throw', 9, 12, False], ['pull', 8, 10, True], ['flash', 6, 9, False], ['whirl', 12, 26, True], ['talk', 8, 10, True], ['death', 12, 12, False]],
    lurker=[['stand', 8, 5, True], ['walk', 12, 9, True], ['swing', 11, 14, False], ['wind', 6, 8, False], ['lunge', 8, 12, True], ['cry', 8, 10, True], ['climb', 14, 8, False], ['death', 12, 12, False]])
# what flies and falls: model -> (the sheet in art/effects, its rows). The size of the sheets stays as it is
PROPS = dict(p_shield='shieldfly', p_scythe='scythefly', p_cleaver='cleaverfly', p_sword='swordfall', p_coffin='oldcoffin', p_twigarm='twigarm', p_twigseg='twigseg', p_boulder='boulder', p_kunai='kunai', p_kunaiground='kunaiground', p_anchor='anchorfly')
ROWS.update(p_kunai=[['fly', 1, 1, True], ['air', 1, 1, True]], p_kunaiground=[['stand', 1, 1, True]], p_anchor=[['rot', 16, 12, True]], p_boulder=[['rot', 8, 12, True]], p_shield=[['fly', 8, 24, True]], p_scythe=[['spin', 8, 22, True], ['lie', 1, 1, False]], p_cleaver=[['rot', 8, 20, True]], p_sword=[['fall', 1, 1, False], ['stuck', 1, 1, False]], p_coffin=[['fx', 4, 8, False]], p_twigarm=[['open', 1, 1, False], ['shut', 1, 1, False]], p_twigseg=[['fx', 1, 1, False]])
CAN.update({n: (340, 300, 170, 200) for n in PROPS})
# what the game has to know about a sheet: res, sf, body = the size of the body that can be hit, hit = where a blow lands (back, front, low, high)
INFO = {n: dict(res=1.5, sf=sf, body=list(b), hit={k: list(v) for k, v in h.items()}) for n, sf, b, h in (
    ('zombie_boss', 1.5, (49, 127), dict(swing=(4, 104, 20, 168))), ('pharaoh_boss', 1.5, (48, 152), {}), ('werewolf_boss', 1.5, (52, 125), dict(swing=(4, 78, 24, 156))),
    ('vampire_boss', 1.5, (46, 156), dict(swing=(4, 78, 24, 172))), ('frank', 1.6, (72, 148), dict(swing=(4, 100, 6, 203))), ('frankhand', 1.1, (44, 38), {}),
    ('jack', 1.5, (56, 142), dict(swing=(4, 98, 0, 185))), ('shinigami', 1.5, (56, 150), dict(swing=(-14, 108, 0, 186))), ('abyss_boss', 1.7, (68, 166), dict(swing=(4, 94, 30, 188))),
    ('dragon_boss', 1.59375, (158, 310), dict(swing=(-14, 172, 30, 262))), ('god', 2.6, (131, 262), dict(swing=(-14, 126, 0, 330), swing2=(4, 236, 0, 340))), ('witch', 1.4, (56, 142), {}),
    ('baron', 1.5, (60, 154), dict(swing=(-14, 98, 0, 180))), ('doll', 1.5, (56, 152), dict(swing=(-10, 66, 0, 140))), ('doll2', 1.5, (64, 246), {}), ('dollarm', 1.5, (52, 40), {}),
    ('gargoyle', 1.5, (70, 102), {}), ('reaper', 1.5, (60, 158), dict(swing=(-14, 112, 0, 196))), ('murderer', 1.5, (66, 144), dict(swing=(-14, 100, 0, 190))), ('lurker', 1.6, (78, 124), dict(swing=(4, 98, 0, 148))))}
INFO['dragon_boss']['res'] = 2
