"""The remade Fighters (their looks; the moves come later): names, canvas, size of the head, colours. The models are in heroes3d.py."""
FNAMES = dict(john='John', jane='Jane', jones='Jones', jaggy='Jaggy', jaggy_ww='Jaggy as a werewolf', jracula='Jracula', jasper='Jasper', jackson='Jackson', juno='Juno', jacques='Jacques', jragon='Jragon', jerome='Jerome', jupiter='Jupiter')
FCAN = {n: (300, 230, 150, 180) for n in FNAMES}
FHEAD = {n: 1.056 for n in FNAMES}; FHEAD.update(jaggy_ww=1.1, jracula=1.1, jupiter=1.1)
FBODY = {}      # name -> how much deeper and broader than the bones chest and hips are
# the faces that are set pixel by pixel (alienpix.stamp): colour of eyes and brows, form of the eyes (faces.SHAPES), beard = a little skin under the lip, thick = brows of 2 pixels, sk = the skin
FFACE = dict(john=dict(c='#4a7c34', brow='#2e1d16', beard=1), jane=dict(c='#3f8f4c', brow='#8a4618', shape=('round', 'lash'), arch=1, blush=1, small=1, lip=(190, 66, 78)), jones=dict(c='#3f8fd4', brow='#73757f', beard=1, tache='#b2b5c0', shape=('droop',)), jaggy=dict(sk='tan', c='#b06c20', brow='#38241a', beard=1, shape=('round', 'up')),
             jracula=dict(sk='rpale', c='#c01c30', brow='#1a161e', shape=('long', 'up', 'narrow'), fangs=1, mad=.3), jasper=dict(noeyes=1, bigtache='#c9cbd4', brow='#8a8c98', c='#3f8fd4'), jackson=dict(sk='tan', c='#2f78d8', brow='#2c1a0f', shape=('round',)), juno=dict(c='#d8202c', brow='#191825', shape=('up', 'up', 'narrow', 'lash'), nomouth=1),
             jacques=dict(c='#3f8fb4', brow='#82848e', beard=1, tache='#c6c7d0', thick=2, shape=('droop', 'hooded')), jragon=dict(sk='dred', c='#f0a010', white='#ffd84a', brow='#18141c', thick=2, mad=.8, fangs=1, glow=1, lip=(60, 8, 16)), jerome=dict(c='#2f86e0', brow='#a8782c', shape=('flat', 'narrow')), jupiter=dict(sk='pskin', c='#2f80e8', brow='#82848e', beard=1, tache='#c3c5cd', thick=2, shape=('long', 'hooded')))
FCOL = dict(
    bsteel='#aab4c6', ablaze='#ffdc5c', ablaze2='#efb42c', astock='#e0a430',
    eard='#b06a50',    jshld='#9a6438', efade='#c49a62', rpart='#b9afc0', vblue='#2f74ec',
    fstraw='#f6e48c',
    fclaw='#d8cdbc',
    nhair2='#8d4e1c', jogrey2='#646572', gmane2='#38241a', rhair2='#1a161e', shair2='#73757f', khair2='#2c1a0f', uhair2='#191825', qgrey2='#6e707c', dhr2='#18141c', ehair2='#b08234', phair2='#72747f',
    nbrow='#8a4618', gbrow='#82848e', bbrow='#38241a', kbrow='#1a161e', ebrow='#a8782c', rvest='#7a1a2a', gpad='#5a3723', qred='#a42c34', kplaid2='#8cca80',
    jvest='#6b4630', jhair2='#3a2418', jbrow='#2e1d16', lash='#1e141a', fshaft='#b8925c',
    # everybody
    crav='#f0edf6', lipm='#a8604c', eyew='#ffffff', eyeb='#16121c', eyel='#241a20', lipd='#8c4038', sk='#f0bd99', skd='#cf8f74', tan='#d3a074', tand='#a96f4c', glove='#5c3c28', glove2='#4a2c1c', fboot='#704628', boot2='#45291a', trs='#3f3a48', linen='#efe6d0',
    # John
    jgreen='#28593b', jgreen2='#1b3f2e', jtrim='#b8924c', jhair='#472e23', jpad='#5a3723', jfur='#d8d0c4', eyejo='#4a9c34', jred='#8c3038',
    # Jane
    navy='#2c4160', navy2='#1d2b42', nsky='#6c86a4', nhair='#d0742a', nhat='#3a3c45', nhat2='#33343f', nband='#22304a', nred='#b0303c', eyeja='#3fa050', stock='#9c6034', gunm='#8a92a2',
    # Jones
    jop='#564671', jop2='#43365a', jogrey='#888994', eyejn='#3f8fd4', rune='#62dcff', brass='#cc9836', scarf='#ac3038', staffw='#6a4830', gaunt='#5a5e6b',
    # Jaggy
    gmane='#573a28', gvest='#824a2a', gvest2='#653821', gpants='#50392e', gboot='#24242c', eyejg='#b06c20', wfur='#806a56', wfur2='#5c4a3c', wfur3='#a8927a', wear2='#a8605c', eyew2='#ffb020',
    # Jracula
    rpale='#dcd4dc', rpaled='#a69aac', rhair='#2c2632', rcoat='#25232e', rcoat2='#17161e', rred='#8a1a2a', rred2='#560e1c', eyer='#a01c30',
    # Jasper
    scoat='#dde2e9', scoat2='#adb6c4', shair='#a0a2ab', stie='#a42c34', srub='#2f86e4', strs='#7e644e', lens='#a6e0ec', sflu='#6cf04c', board='#a46a38', page='#f2efe4', sline='#a09c94', sclip='#aeb8c8',
    # Jackson
    khat='#dcb04c', khat2='#ae8028', khair='#46301f', kjkt='#9c6432', kjkt2='#784822', kden='#2a437e', kden2='#6e8cc4', krope='#c09a58', kplaid='#36803a', eyek='#2f86e8', kfea='#5c6c7c', kiron='#8c98a8', khaft='#906238',
    # Juno
    uhair='#29293b', ured='#641828', ured2='#420f1a', usil='#84879c', umask='#23232e', ugl='#2f2f3b', uleg='#2d2d39', eyeu='#e8202c', urib='#ec2c34',
    # Jacques
    qblue='#2744ac', qblue2='#1a2c78', qgrey='#9596a2', qanch='#98a3b4', qanch2='#656f80', eyeq='#3f8fb4', qbtn='#f0d070', qvest='#d2cab0', qtrs='#363a46',
    # Jragon
    dred='#c23a2c', dbrz='#b4762e', dred2='#8e1f22', dhorna='#b09870', dhornb='#6c4c34', dhr='#28222c', eyed='#ffc22a', dpant='#38313c', dlea='#472c1e', dax='#b4bece', flame='#ff8420', flameh='#ffe060',
    # Jerome
    ewhite='#d0d5e2', ewhite2='#9aa2ba', egold='#dcae42', ered='#b02a3a', ehair='#e0b454', eblk='#2b2b36', ebook='#7a2e24', epage='#f0e4c0', holy='#ffe484', eyee='#2f86e0',
    # Jupiter
    pskin='#dba486', pskind='#ad7560', phair='#9c9ea9', ptoga='#dadeea', ptoga2='#b8bed0', volt2='#58b8ff', eyep='#2f8cf0')
# the five tones of these colours are those of the older sprites (styles.py, newcast.py); alienpix.pixels3 makes three flat ones of them, as hd.py does
FRAMP = dict(ablaze=('#c07c14', '#efb42c', '#ffdc5c', '#fff2a8', '#ffffff'), ablaze2=('#84500c', '#c07c14', '#efb42c', '#ffdc5c', '#fff2a8'), astock=('#84500c', '#b8781a', '#e0a430', '#f6cc5c', '#fff0a8'), jshld=('#3c2214', '#6a4024', '#9a6438', '#b87e4e', '#d29c6c'), efade=('#7a5232', '#a67a4a', '#c9a06a', '#dab67e', '#e8ca96'), vblue=('#1238a0', '#1c54cc', '#2f74ec', '#5aa0ff', '#a4d0ff'), fstraw=('#8a6a24', '#d0ac48', '#f6e48c', '#fff2b4', '#fffad8'), fclaw=('#5a4a48', '#94857c', '#d8cdbc', '#efe8da', '#fffaf0'),
             nhair2=('#3e220c', '#633714', '#8d4e1c', '#b06223', '#d0742a'), jogrey2=('#35363f', '#43444f', '#646572', '#888994', '#a6a7b1'), gmane2=('#190f0a', '#20130d', '#38241a', '#573a28', '#75523a'), rhair2=('#09080c', '#0c0a0f', '#1a161e', '#2c2632', '#433b4a'), shair2=('#3b3c44', '#4a4c56', '#73757f', '#a0a2ab', '#c6c8cf'), khair2=('#130b06', '#180e08', '#2c1a0f', '#46301f', '#644732'), uhair2=('#090810', '#0c0b14', '#191825', '#29293b', '#3f4058'), qgrey2=('#3b3c44', '#4a4b56', '#6e707c', '#9596a2', '#b4b5be'), dhr2=('#09080c', '#0c0a10', '#18141c', '#28222c', '#3c3440'), ehair2=('#614119', '#7a5220', '#b08234', '#e0b454', '#f2d27c'), phair2=('#3c3e48', '#4c4e5a', '#72747f', '#9c9ea9', '#bcbec7'), nhat=('#0c0d12', '#17181f', '#272832', '#3c3e4a', '#565967'),
             dbrz=('#4a2a12', '#7c4c1e', '#b4762e', '#d6a050', '#f2d08c'), jgreen=('#10261f', '#1b3f2e', '#28593b', '#387449', '#569159'), jtrim=('#5a4422', '#8a6a34', '#b8924c', '#d2b06a', '#e8cf94'),
             jhair=('#1a100c', '#2e1d16', '#472e23', '#614232', '#835c46'), jpad=('#22130c', '#3c2316', '#5a3723', '#7a5036', '#9e7252'),
             navy=('#121a29', '#1d2b42', '#2c4160', '#41597c', '#6480a0'), nsky=('#2c3c54', '#48607e', '#6c86a4', '#8ea6c0', '#b4c8da'),
             nred=('#4a101c', '#7c1c2c', '#b0303c', '#cc4c4e', '#e47a70'),
             jop=('#251d36', '#3c3052', '#564671', '#705e8c', '#9080a8'), jogrey=('#43444f', '#646572', '#888994', '#a6a7b1', '#c6c7cf'),
             brass=('#5c3c14', '#946420', '#cc9836', '#e6be62', '#f8e4a0'), scarf=('#4a101c', '#7c1c2c', '#ac3038', '#c84c4c', '#e07a70'),
             gaunt=('#23242c', '#3c3f4a', '#5a5e6b', '#7a7f8d', '#a3a9b6'), tan=('#6f4230', '#a96f4c', '#d3a074', '#e4b98e', '#f2cfa8'),
             gmane=('#20130d', '#38241a', '#573a28', '#75523a', '#977054'), gvest=('#34190e', '#5a2f1a', '#824a2a', '#a66a42', '#c68c60'),
             gvest2=('#26130b', '#442315', '#653821', '#855034', '#a66f4c'), gpants=('#201612', '#362620', '#50392e', '#6c5042', '#8c6c5a'),
             gboot=('#09090c', '#15151a', '#24242c', '#363640', '#50505c'), rpale=('#6c6078', '#a69aac', '#dcd4dc', '#f1ebef', '#fffdfd'),
             rhair=('#0c0a0f', '#1a161e', '#2c2632', '#433b4a', '#665c70'), rcoat=('#0c0b10', '#17161e', '#25232e', '#383542', '#55505f'),
             rred=('#2c0610', '#560e1c', '#8a1a2a', '#b43242', '#d65c64'), scoat=('#7c8698', '#adb6c4', '#dde2e9', '#f3f5f8', '#ffffff'),
             shair=('#4a4c56', '#73757f', '#a0a2ab', '#c6c8cf', '#ececf0'), stie=('#4a0f16', '#741a22', '#a42c34', '#c84c4c', '#e88880'),
             srub=('#123a7a', '#1d5bb4', '#2f86e4', '#66b0f8', '#b4dcff'), strs=('#3a2c24', '#594536', '#7e644e', '#a0846a', '#c4a88c'),
             board=('#4a2a14', '#754522', '#a46a38', '#c88e56', '#e8b884'), page=('#a8a498', '#d2cec0', '#f2efe4', '#fbfaf4', '#ffffff'),
             sclip=('#4c5464', '#7a8496', '#aeb8c8', '#d8e0ea', '#ffffff'), khat=('#7a5418', '#ae8028', '#dcb04c', '#f0d07a', '#fdeeb4'),
             kjkt=('#3e2010', '#6a3c1c', '#9c6432', '#c68a50', '#e8b880'), kjkt2=('#2c160a', '#4e2a14', '#784822', '#a06a38', '#c89460'),
             khair=('#180e08', '#2c1a0f', '#46301f', '#644732', '#866349'), kden=('#101a38', '#1b2c58', '#2a437e', '#4263a4', '#6e8fc8'),
             kden2=('#2c4272', '#46639c', '#6e8cc4', '#98b2de', '#c8d8f2'), krope=('#5e4420', '#8c6a36', '#c09a58', '#dec080', '#f4e0ac'),
             kiron=('#343a44', '#5a6472', '#8c98a8', '#c0cad6', '#f2f6fa'), khaft=('#3e2614', '#644022', '#906238', '#b48650', '#d8ae78'),
             kplaid=('#143a1c', '#22592a', '#36803a', '#58a454', '#8cca80'), uhair=('#0c0b14', '#191825', '#29293b', '#3f4058', '#626582'),
             ured=('#22080e', '#420f1a', '#641828', '#842638', '#a8424c'), usil=('#3a3a48', '#5c5e70', '#84879c', '#aaaec0', '#d2d6e2'),
             umask=('#0b0b10', '#16161e', '#23232e', '#343442', '#4c4c5e'), ugl=('#121218', '#1f1f28', '#2f2f3b', '#434352', '#5e5e70'),
             uleg=('#121218', '#1e1e27', '#2d2d39', '#3f3f4e', '#58586a'), qblue=('#101a4a', '#1a2c78', '#2744ac', '#4468d0', '#7c9cec'),
             qgrey=('#4a4b56', '#6e707c', '#9596a2', '#b4b5be', '#d6d7de'), qanch=('#3c4452', '#656f80', '#98a3b4', '#c4ccd8', '#f0f4fa'),
             qtrs=('#16181f', '#242730', '#363a46', '#4c515f', '#696f7e'), qvest=('#6a6456', '#a09880', '#d2cab0', '#e8e2cc', '#fbf8ec'),
             dred=('#5a1018', '#8e1f22', '#c23a2c', '#d9543a', '#ec7a52'), dhorna=('#4a3a28', '#7c664a', '#b09870', '#d6c49c', '#f2e8cc'),
             dhr=('#0c0a10', '#18141c', '#28222c', '#3c3440', '#58505c'), dpant=('#17141a', '#262129', '#38313c', '#4e4652', '#6c6270'),
             dlea=('#1a100c', '#2e1c14', '#472c1e', '#61402c', '#7e583e'), dax=('#4a5262', '#7c8698', '#b4bece', '#dbe2ec', '#ffffff'),
             ewhite=('#626a86', '#9aa2ba', '#d0d5e2', '#eff1f7', '#ffffff'), egold=('#6a4a14', '#a87a24', '#dcae42', '#f2d070', '#fff0b4'),
             ered=('#48101c', '#7c1a2a', '#b02a3a', '#cc4850', '#e47a76'), ehair=('#7a5220', '#b08234', '#e0b454', '#f2d27c', '#fdeaae'),
             eblk=('#101016', '#1c1c25', '#2b2b36', '#3d3d4a', '#565664'), ebook=('#2a100e', '#4c1c18', '#7a2e24', '#9c4634', '#c06a50'),
             epage=('#a08a5c', '#cdb98a', '#f0e4c0', '#fbf4dc', '#ffffff'), pskin=('#6e3f34', '#ad7560', '#dba486', '#eec2a4', '#fbdfc8'),
             phair=('#4c4e5a', '#72747f', '#9c9ea9', '#bcbec7', '#dcdde3'), ptoga=('#7a8098', '#aab0c4', '#dadeea', '#f2f4fa', '#ffffff'),
             ptoga2=('#5c6280', '#8a90aa', '#b8bed0', '#d4d8e6', '#eceef6'), jgreen2=('#0c1e18', '#10261f', '#1b3f2e', '#28593b', '#387449'),
             navy2=('#0e1420', '#121a29', '#1d2b42', '#2c4160', '#41597c'), rcoat2=('#09080c', '#0c0b10', '#17161e', '#25232e', '#383542'),
             rred2=('#23040c', '#2c0610', '#560e1c', '#8a1a2a', '#b43242'), scoat2=('#636b79', '#7c8698', '#adb6c4', '#dde2e9', '#f3f5f8'),
             ured2=('#1b060b', '#22080e', '#420f1a', '#641828', '#842638'), qblue2=('#0c143b', '#101a4a', '#1a2c78', '#2744ac', '#4468d0'),
             dred2=('#480c13', '#5a1018', '#8e1f22', '#c23a2c', '#d9543a'), ewhite2=('#4e546b', '#626a86', '#9aa2ba', '#d0d5e2', '#eff1f7'),
             tand=('#583426', '#6f4230', '#a96f4c', '#d3a074', '#e4b98e'), pskind=('#583229', '#6e3f34', '#ad7560', '#dba486', '#eec2a4'),
             rpaled=('#564c60', '#6c6078', '#a69aac', '#dcd4dc', '#f1ebef'), khat2=('#614313', '#7a5418', '#ae8028', '#dcb04c', '#f0d07a'),
             qanch2=('#303641', '#3c4452', '#656f80', '#98a3b4', '#c4ccd8'), sk=('#8f5548', '#cf8f74', '#f0bd99', '#f9d2b2', '#fde2c8'),
             skd=('#724439', '#8f5548', '#cf8f74', '#f0bd99', '#f9d2b2'))
for k_ in ('john', 'jupiter', 'jacques', 'juno', 'jackson'): FFACE[k_]['strands'] = 1      # every lock of their hair gets its line
# ---- the moves. FROWS: row, pictures, per second, repeats. A name with _free = bare hands, _gold = the same pictures with the blade in gold
FROWS = dict(john=[('stand', 6, 6, True), ('walk', 8, 12, True), ('jump', 3, 6, False), ('fall', 5, 4, False), ('dead', 4, 4, False), ('melee', 7, 12, False), ('range', 6, 12, False), ('special', 8, 10, False), ('jrange', 6, 12, False), ('combo', 8, 12, False), ('melee2', 6, 12, False), ('melee3', 8, 10, False), ('jup', 5, 14, False), ('dashatk', 6, 14, False), ('jmelee', 5, 13, False), ('flip', 8, 16, False), ('hurt', 4, 9, True), ('block', 4, 5, True), ('getup', 8, 14, False), ('srange', 7, 12, False), ('win', 8, 10, False), ('grab', 4, 14, False), ('ghit', 4, 15, False), ('throw', 6, 15, False), ('held', 4, 8, True), ('djump', 4, 10, False), ('djatk', 6, 14, False)],
             john_free=[('stand', 6, 6, True), ('walk', 8, 12, True), ('jump', 3, 6, False), ('fall', 5, 4, False), ('dead', 4, 4, False), ('melee', 6, 16, False), ('range', 6, 12, False), ('jrange', 6, 12, False), ('melee2', 6, 16, False), ('melee3', 8, 14, False), ('dashatk', 6, 14, False), ('jmelee', 5, 13, False), ('flip', 8, 16, False), ('hurt', 4, 9, True), ('block', 4, 5, True), ('getup', 8, 14, False), ('win', 8, 10, False), ('grab', 4, 14, False), ('ghit', 4, 15, False), ('throw', 6, 15, False), ('held', 4, 8, True), ('djump', 4, 10, False), ('djatk', 6, 14, False)])
FROWS['john_gold'] = FROWS['john']
# which pictures of a row leave a blur: the blow itself
FTRAIL = dict(john=dict(melee=(3, 4), melee2=(3, 4), melee3=(4, 5), jup=(2, 3), jmelee=(2, 3), djatk=(2, 3), combo=(1, 7), getup=[(2, 3), (6, 7)]))
SAME = dict(john_gold='john')      # drawn from the renders of
BASE = lambda n: n.replace('_gold', '').replace('_free', '')
for k_ in ('john_free', 'john_gold'): FCAN[k_], FHEAD[k_], FFACE[k_] = FCAN['john'], FHEAD['john'], FFACE['john']
GOLDS = dict(blade='ablaze', bsteel='ablaze2', stock='astock', steel='ablaze', gunm='astock', fshaft='ablaze')
