"""Known text lines in the reference screenshots: (file-prefix, text, x_left_ink, y_top, px, py)."""
L = []


def add(f, px, py, *rows):
    for text, x, y in rows:
        L.append((f, text, x, y, px, py))


add('0.04.38', 16.5, 3.5,
    ('LAUNCH ORDER CONFIRMED', 29, 9),
    ('TARGET SELECTION:', 29, 79), ('COMPLETE', 463, 81),
    ('TIME ON TARGET SEQUENCE:', 29, 115), ('COMPLETE', 463, 118),
    ('YIELD SELECTION:', 29, 152), ('COMPLETE', 463, 155),
    ('ENABLE MISSILES', 29, 220),
    ('LAUNCH TIME:', 31, 290), ('BEGIN COUNTDOWN', 256, 292))
add('0.06.25', 26.0, 5.4, ('LAUNCH', 221, 157))
add('0.21.00', 16.1, 3.4,
    ('TIP # 45', 24, 86),
    ('SEATTLE PUBLIC SCHOOL DISTRICT DATANET', 22, 120),
    ('USER PASSWORD:  pencil', 66, 185))
add('0.21.13', 15.9, 3.6,
    ('STUDENT NAME:  Lightman, David L.', 28, 18),
    ('COURSE TITLE', 70, 117), ('GRADE', 408, 117),
    ('BIOLOGY 2', 67, 189), ('ENGLISH 11B', 67, 225), ('WORLD HISTORY 11B', 67, 262), ('TRIG 2', 67, 298),
    ('LIGGE', 553, 189), ('TURMA', 553, 225), ('DWYER', 553, 262), ('DICKE', 553, 298))
add('0.21.32', 15.9, 3.6,
    ('STUDENT NAME:  Lightman, David L.', 26, 18),
    ('COURSE TITLE', 68, 117), ('GRADE', 406, 117))
add('0.22.00', 22.4, 5.6,
    ('COURSE TITLE', 24, 56), ('GRADE', 490, 56),
    ('BIOLOGY 2', 26, 168), ('ENGLISH 11B', 26, 223), ('WORLD HISTORY 11B', 26, 277))
add('0.22.38', 25.7, 5.85,
    ('GRADE', 210, 20), ('TEACHER', 447, 20),
    ('LIGGET', 445, 135), ('ROBINSO', 445, 195), ('DWYER', 445, 255))
for k in range(11):
    add('0.26.58', 11.1, 2.5,
        ('(311) 437-99%02d' % (78 + k), 15, 67 + 25.1 * k),
        ('(311) 767-99%02d' % (78 + k), 208, 67 + 25.1 * k))
add('0.30.09', 10.9, 2.45,
    ('LOGON:  Help Logon', 78, 37), ('HELP NOT AVAILABLE', 76, 84), ('LOGON:  Help Games', 73, 160),
    ("'GAMES' REFERS TO MODELS, SIMULATIONS AND GAMES", 70, 209),
    ('WHICH HAVE TACTICAL AND STRATEGIC APPLIC', 70, 236))
add('0.30.47', 10.87, 2.25, ('List Games', 69, 23),
    *[(t, 68, 68 + 22.1 * i) for i, t in enumerate(
        ["FALKEN'S MAZE", 'BLACK JACK', 'GIN RUMMY', 'HEARTS', 'BRIDGE',
         'CHECKERS', 'CHESS', 'POKER', 'FIGHTER COMBAT', 'GUERRILLA ENGAGEMENT'])])
add('0.31.05', 10.95, 2.3,
    *[(t, 70, y) for t, y in [
        ('POKER', 24), ('FIGHTER COMBAT', 48), ('GUERRILLA ENGAGEMENT', 71), ('DESERT WARFARE', 95),
        ('AIR-TO-GROUND ACTIONS', 119), ('THEATERWIDE TACTICAL WARFARE', 143),
        ('THEATERWIDE BIOTOXIC AND CHEMICAL WARFARE', 168), ('GLOBAL THERMONUCLEAR WAR', 207)]])
add('0.39.32', 19.3, 4.7, ('GREETINGS PROFESSOR FALKEN.', 66, 84))
add('0.41.14', 19.7, 4.8,
    ('WHICH SIDE DO YOU WANT?', 71, 23), ('1.', 113, 117), ('UNITED STATES', 227, 117), ('2.', 108, 165), ('SOVIET UNION', 227, 165),
    ('PLEASE CHOOSE ONE:', 71, 257), ('2', 403, 257))
add('1.44.35', 19.8, 4.6,
    ('CHANGES LOCKED OUT', 130, 38), ('** IMPROPER REQUEST **', 93, 163), ('** ACCESS', 114, 243), ('DENIED **', 326, 243))
