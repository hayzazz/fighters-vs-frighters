"""The Frighters of the Sinister Sector: which pictures there are (row, pictures, per second, repeats), how large the canvas is (width, height, where he stands), the colours, and what the game wants to know about a sheet."""
MIN = [['death', 8, 10, False], ['drained', 4, 8, True], ['hurt', 4, 12, False]]
ROWS = dict(
    grey=[['stand', 6, 6, True], ['walk', 8, 10, True], ['swing', 7, 11, False], *MIN],
    skitter=[['stand', 6, 8, True], ['walk', 8, 18, True], ['wall', 8, 18, True], ['pounce', 5, 9, False], ['swing', 6, 12, False], *MIN],
    infested=[['stand', 6, 6, True], ['walk', 8, 9, True], *MIN],
    sandworm=[['rise', 6, 12, False], ['stand', 8, 9, True], ['swing', 9, 12, False], ['sink', 6, 12, False], *MIN],
    infestedlash=[['lash', 13, 12, False]], wormhole=[['back', 1, 1, True], ['front', 1, 1, True]], wormtrack=[['dig', 6, 12, True]], comstretch=[['stretch', 18, 12, False]], cosmicbolt=[['fly', 4, 16, True]],
    commander=[['stand', 8, 7, True], ['walk', 12, 11, True], ['talk', 8, 9, True], ['shoot', 7, 11, False], ['swing', 10, 14, False], ['break', 14, 10, False], ['stand_b', 8, 9, True], ['walk_b', 12, 15, True], ['talk_b', 8, 10, True], ['swing_b', 12, 16, False], ['lash', 10, 12, False], ['death', 12, 10, False]],
)
CAN = dict(grey=(200, 180, 100, 145), skitter=(190, 150, 95, 112), infested=(220, 190, 110, 150), sandworm=(300, 240, 120, 205), commander=(440, 330, 210, 285), infestedlash=(420, 190, 110, 150), wormhole=(120, 70, 60, 42), wormtrack=(150, 90, 75, 62), comstretch=(950, 330, 160, 285), cosmicbolt=(90, 40, 52, 20))
INFO = dict(grey=dict(sf=1, body=[30, 100], hit=dict(swing=[-12, 64, 10, 98])), skitter=dict(sf=1, body=[56, 36], hit=dict(swing=[-10, 50, 0, 44])), infested=dict(sf=1, body=[34, 92]), sandworm=dict(sf=1, body=[46, 100], hit=dict(swing=[-12, 92, 0, 96])), commander=dict(sf=1.5, body=[60, 156], hit=dict(swing=[-12, 88, 10, 116])), infestedlash=dict(mid=False, sf=1, body=[34, 92]), wormhole=dict(folder='effects'), wormtrack=dict(folder='effects'), comstretch=dict(mid=False, sf=1.5, body=[60, 156]), cosmicbolt=dict(folder='effects'))
COL = dict(
    grey='#8d9a98', gshade='#6f7c80', eye='#1a1624', glint='#f4f6ff', mouth='#3a1420', tooth='#eeeae2', claw='#4a4a58', gum='#7c3c4c',
    chitin='#263a33', chitin2='#4c7a3c', belly='#7c9a4c', eyeg='#c8f03c', jawin='#6c2034', sprout='#86d048',
    camo='#66703c', camo1='#4a5230', camo2='#8c8452', camo3='#33382c', boot='#3a322c', vest='#4c5038', strap='#33322a', pouch='#6a6840', skin='#b8a894', vein='#4c4458', hair='#3c3028', helmet='#5c6640', goo='#2a2838', goo2='#3a3850', eyegreen='#7cff4c', blood='#7c2030', metal='#8c94a0',
    worm='#767a3c', worm2='#5c5a30', wormb='#a08c54', throat='#8c2c34', throat2='#3c1018', dirt='#8a6a48', dirt2='#6a4e38',
    cskin='#7c8596', cskin2='#5c6478', plate='#282a3a', plate2='#454a62', trim='#6c7294', visor='#101018', gun='#2e3040', gunl='#565c78', laser='#b45cff', cube='#2c2440', cubel='#c060ff', hole='#14101c', pupil='#0c0a12')
