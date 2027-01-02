"""The remade bosses: their names, the size of their canvas (width, height, where they stand) and their colours."""
NAMES = dict(zombie_boss='The Grave Giant', pharaoh_boss='The Cursed Pharaoh', werewolf_boss='The Alpha Wolf', vampire_boss='The Count', frank='The Professor\u2019s Monster', jack='Jack the Reaper', shinigami='The Shinigami', abyss_boss='The Drowned Dreamer', dragon_boss='The Infernal Drake', god='The Fallen Deity', witch='The Swamp Witch', baron='The Betrayed Baron', doll='The Possessed Doll', gargoyle='The Gargoyle', reaper='Death', murderer='The Masked Murderer', lurker='The Swamp Lurker')
CAN = {n: (460, 340, 230, 290) for n in NAMES}; CAN['dragon_boss'] = CAN['god'] = (640, 480, 320, 410)
# how much larger than natural the head is, so that it is as large as on the old sprites
HEAD = dict(zombie_boss=1.35, pharaoh_boss=1.5, werewolf_boss=1.38, vampire_boss=1.55, frank=1.32, jack=1.1, shinigami=1.35, abyss_boss=1.5, dragon_boss=1.25, god=1.3, witch=1.3, baron=1.55, doll=1.16, gargoyle=1.25, reaper=1.35, murderer=1.38, lurker=1.35)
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
    hag='#84b050', hag2='#547838', robe='#5a3884', robe2='#3a2258', hat='#48306c', ghair='#a8a8a0', broom='#d0a448', bwood='#7c5430', shroom='#d84838', glassg='#7cf060', glassb='#58c8ff', lamp='#ffc848',
    # Betrayed Baron
    plate_='#c0c8d4', plated='#8088a0', bcape='#243a78', bcape2='#16244c', bskin='#dcd8e4', bskin2='#9c98b0', bhair='#2c2a3c', ice='#78d0ff', silver='#d8dce4',
    # Gargoyle, Death, Masked Murderer, Swamp Lurker
    gstone='#9a9eac', gstone2='#6a6e80', gwing='#565c70', gcrack='#2e303c', rcloak='#3a3450', rcloak2='#4c4568', rlining='#1c1826', dwood_='#5c3c30', glassw='#b8c8d8', mskin='#c89478', mtrous='#4c424c', apron='#7a5038', tmask='#94602c', tmask2='#5c3818', lsk='#3c8848', lsk2='#245c38', lbel='#a8a85c', lbel2='#7c7c40', lfin='#78b860', lily='#4c9040', lpink='#e890b8',
    # Possessed Doll
    porc='#e8d6c6', porc2='#b09884', blush='#f0988c', dcoat='#2c54b8', dcoat2='#1a3274', dhair='#2c2430', lips='#c82830', dshirt='#e8e4ec', pegs='#c89058', hex='#b060ff', dtrous='#22284c')
