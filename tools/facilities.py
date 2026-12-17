"""Plans for the prison, foundry and laboratory. Coordinates are inclusive Ogmo cells."""


def prison(m):
    m.hints = ("Silver key: NW records", "Gold key: NE warden's office", "Escape through the SE docks")
    # Cell block. The broken bunk opens onto an unmarked, narrow laundry drain.
    m.room("South cells", "cell", 4, 32, 20, 38)
    for x in (8, 12, 16):
        m.wall(x, 35, x, 38, 1)
    m.wall(4, 35, 4, 38, 1)
    m.path((5, 37), (2, 37), (2, 21), (6, 21), width=1)
    m.room("Laundry", "store", 5, 19, 13, 28)
    m.path((10, 27), (10, 33))
    m.room("Receiving", "gate", 23, 31, 32, 38)
    m.rect(20, 32, 24, 34)
    m.room("Sick bay", "medical", 24, 25, 29, 28)
    m.rect(27, 28, 27, 31)
    m.door(27, 30, "silver")
    m.room("Exercise court", "yard", 16, 12, 32, 23)
    m.rect(16, 23, 21, 27)
    m.rect(18, 27, 19, 32)
    m.rect(13, 21, 16, 22)
    m.rect(20, 25, 24, 26)
    m.wall(22, 16, 26, 18, 1)
    m.wall(23, 15, 25, 19, 1)
    m.wall(16, 12, 18, 13)
    m.room("Visitor gallery", "archive", 5, 13, 12, 16)
    m.rect(7, 16, 8, 19)
    m.rect(12, 15, 16, 15)
    m.room("Records", "office", 4, 3, 14, 10)
    m.rect(6, 10, 7, 13)
    m.rect(13, 8, 17, 9)
    m.room("Clerks' stairs", "archive", 17, 4, 22, 10)
    m.rect(20, 10, 21, 12)
    m.room("Watch house", "barracks", 25, 3, 31, 9)
    m.rect(22, 6, 25, 7)
    m.rect(29, 9, 29, 12)
    m.door(29, 10, "silver")
    # The warden has a public entrance on the north bridge and a back stair from stores.
    m.room("Warden", "office", 36, 3, 49, 10)
    m.rect(31, 6, 36, 6)
    m.door(34, 6, "silver")
    m.wall(41, 3, 41, 6, 4)
    m.room("Guard quarters", "barracks", 36, 13, 45, 17)
    m.rect(38, 10, 39, 13)
    m.path((44, 15), (48, 15), (48, 9))
    m.room("Impound", "store", 36, 22, 49, 28)
    m.rect(40, 17, 40, 22)
    m.door(40, 20, "silver")
    m.rect(32, 22, 36, 23)
    m.path((31, 33), (37, 33), (37, 27))
    m.room("Contraband", "tunnel", 46, 18, 51, 20)
    m.rect(49, 15, 50, 18)
    m.room("River sluice", "tunnel", 42, 32, 50, 38)
    m.rect(38, 34, 42, 34)
    m.rect(46, 28, 46, 32)
    m.door(40, 34)
    m.door(46, 30)
    m.wall(44, 35, 46, 36, 1)
    m.hero(6, 36)
    m.exit(49, 36)
    m.item(6, 5, "SilverKey")
    m.item(46, 5, "GoldKey")
    m.sign(11, 31, "VISITS   N")
    m.sign(9, 12, "RECORDS")
    m.sign(23, 11, "WARDEN   E")
    m.sign(37, 21, "STAFF")
    m.sign(34, 32, "DOCKS   E")
    m.furnish("bed", (7, 38), (11, 38), (15, 38), (19, 38), (24, 28), (25, 28),
              (26, 3), (28, 3), (30, 3), (36, 13), (36, 15), (36, 17), (43, 13))
    m.furnish("desk", (7, 8), (8, 8), (9, 8), (11, 15), (19, 6), (42, 7), (43, 7),
              (45, 7), (46, 7), (24, 36), (25, 36), (29, 33))
    m.furnish("rack", (4, 5), (4, 6), (10, 4), (10, 5), (12, 4), (12, 5),
              (17, 4), (17, 5), (5, 14), (44, 10), (49, 4), (49, 5), (38, 25))
    m.furnish("tank", (7, 23), (8, 23), (10, 20), (11, 20), (12, 20), (45, 38))
    m.furnish("crate", (9, 26), (12, 27), (13, 27), (27, 37), (28, 37), (40, 25),
              (41, 25), (41, 26), (44, 23), (44, 24), (48, 27), (49, 27), (50, 38))
    m.furnish("plant", (18, 16), (22, 13), (30, 14), (30, 15), (28, 21), (20, 22),
              (16, 26), (36, 3), (48, 10), (13, 3), (24, 31))
    m.furnish("rubble", (5, 38), (5, 27), (7, 19), (47, 20), (42, 38), (50, 33))
    for x, y, kind in [
        (11, 36, "Knife"), (18, 36, "Heal"), (6, 25, "Barrel"), (12, 23, "Grenade"),
        (11, 14, "Heal"), (13, 6, "Gun"), (18, 8, "Barrel"), (26, 8, "Grenade"),
        (17, 19, "Barrel"), (27, 26, "Heal"), (31, 17, "Barrel"), (31, 37, "Knife"),
        (39, 16, "Gun"), (47, 19, "Heal"), (50, 19, "Grenade"), (38, 23, "Barrel"),
        (43, 27, "Heal"), (48, 24, "Barrel"), (43, 33, "Knife")]:
        m.item(x, y, kind)
    posts = {(13, 5), (28, 8), (24, 22), (44, 14), (47, 26)}
    for x, y, facing in [(12, 25, "up"), (13, 5, "down"), (28, 8, "right"),
                         (18, 14, "right"), (24, 22, "up"), (38, 4, "right"),
                         (44, 14, "up"), (26, 34, "down"), (47, 26, "right")]:
        m.guard(x, y, facing, static=(x, y) in posts)
    for x, y, facing in [(8, 15, "right"), (21, 16, "down"), (30, 20, "up"),
                         (30, 36, "left"), (42, 16, "left"), (43, 24, "up")]:
        m.guard(x, y, facing)
    m.turret(25, 13)
    for x, y in [(5, 23), (5, 24), (13, 10), (21, 17), (21, 18), (27, 17), (24, 20),
                 (32, 19), (32, 20), (31, 36), (37, 17), (49, 25), (49, 26), (43, 28)]:
        m.spike(x, y, True)
    m.routes = [
        [(2, 37), (2, 21), (6, 21), (7, 14), (6, 5), (19, 8), (34, 6), (39, 8),
         (47, 8), (46, 5), (48, 15), (40, 20), (46, 30), (49, 36)],
        [(10, 32), (10, 22), (6, 14), (6, 5), (8, 21), (18, 24), (27, 26),
         (27, 30), (37, 33), (40, 20), (38, 11), (47, 8), (46, 5), (38, 11),
         (40, 20), (37, 32), (40, 34), (49, 36)],
    ]


def foundry(m):
    m.hints = ("Silver: SW shift office", "Gold: central distributor", "Reach the NW freight lift")
    # Two operating floors flank a distributor. The catwalk is quicker than the kiln loop,
    # but the open channels give the sentries a clear view across it.
    m.room("Intake", "gate", 47, 3, 56, 10)
    m.hero(53, 6)
    m.room("Stamping mill", "machine", 28, 3, 42, 11)
    m.rect(42, 6, 47, 7)
    m.wall(39, 9, 42, 11, 1)
    m.wall(32, 6, 34, 8, 1)
    m.room("Quench tanks", "machine", 14, 5, 23, 14)
    m.rect(23, 9, 28, 10)
    m.wall(14, 5, 16, 7, 1)
    m.wall(20, 12, 23, 14, 1)
    m.room("Boiler gallery", "machine", 7, 17, 21, 27)
    m.rect(16, 14, 17, 17)
    m.wall(11, 20, 13, 23, 4)
    m.wall(18, 19, 19, 21, 4)
    m.room("West flue", "tunnel", 3, 24, 5, 36)
    m.rect(5, 24, 7, 25)
    m.path((4, 26), (4, 16), (9, 16), (9, 18), width=1)
    m.room("Shift office", "office", 5, 34, 16, 42)
    m.rect(11, 27, 12, 34)
    m.wall(14, 40, 16, 42)
    m.item(8, 39, "SilverKey")
    m.room("Slag pit", "yard", 20, 32, 34, 41)
    m.rect(16, 36, 20, 37)
    m.path((20, 26), (20, 29), (23, 29), (23, 33))
    m.wall(24, 35, 28, 37, 3)
    m.wall(25, 34, 27, 38, 3)
    m.room("Rail yard", "yard", 39, 34, 54, 42)
    m.rect(34, 38, 39, 39)
    m.wall(39, 34, 41, 35)
    m.wall(51, 40, 54, 42)
    m.room("Warehouse", "store", 46, 15, 56, 29)
    m.rect(51, 10, 52, 15)
    m.rect(52, 29, 53, 34)
    m.wall(46, 25, 48, 29)
    m.room("Crane spur", "gate", 38, 21, 42, 32)
    m.rect(42, 23, 46, 24)
    m.rect(40, 32, 41, 36)
    m.rect(34, 32, 39, 33)
    m.room("Overhead service", "tunnel", 39, 14, 46, 16)
    m.rect(40, 12, 40, 14)
    m.path((40, 12), (37, 12), (37, 10), width=1)
    m.rect(41, 16, 41, 21)
    m.room("Lost property", "store", 54, 32, 57, 36)
    m.rect(55, 29, 55, 32)
    m.wall(54, 34, 54, 36, 1)
    m.wall(54, 32, 54, 32, 1)
    # A silver key turns the isolated machine island into a four-way shortcut.
    m.room("Distributor", "machine", 25, 16, 35, 27)
    m.wall(25, 16, 26, 17, 1)
    m.wall(34, 16, 35, 17, 1)
    m.wall(25, 26, 26, 27, 1)
    m.wall(34, 26, 35, 27, 1)
    m.rect(21, 23, 25, 23)
    m.rect(30, 27, 30, 32)
    m.rect(35, 22, 38, 22)
    m.rect(29, 11, 29, 16)
    for x, y in [(23, 23), (30, 29), (37, 22), (29, 14)]:
        m.door(x, y, "silver")
    m.item(31, 21, "GoldKey")
    m.room("Freight lift", "gate", 3, 3, 10, 11)
    m.rect(10, 9, 14, 9)
    m.rect(8, 11, 8, 16)
    m.door(12, 9)
    m.door(8, 13)
    m.exit(5, 5)
    m.sign(51, 3, "MILL   W")
    m.sign(51, 14, "LOADING")
    m.sign(19, 4, "LIFT   W")
    m.sign(11, 33, "PAYROLL")
    m.sign(30, 31, "CORE   N")
    m.sign(43, 36, "SLAG   W")
    m.furnish("machine", (49, 9), (50, 9), (30, 5), (31, 5), (34, 4), (35, 4),
              (37, 7), (38, 7), (17, 10), (18, 10), (19, 10), (10, 21),
              (10, 22), (14, 21), (14, 22), (26, 20), (26, 21), (29, 19),
              (30, 19), (32, 23), (33, 23), (33, 24), (39, 28), (39, 29),
              (22, 38), (23, 38), (31, 36), (32, 36), (6, 10), (9, 6))
    m.furnish("tank", (55, 4), (55, 5), (21, 7), (22, 7), (15, 12), (15, 13),
              (16, 21), (16, 22), (20, 25), (19, 25), (28, 24), (28, 25),
              (34, 20), (34, 21), (40, 25), (41, 25), (27, 33), (53, 23))
    m.furnish("crate", (48, 8), (49, 8), (48, 17), (49, 17), (48, 18),
              (52, 19), (53, 19), (54, 19), (52, 20), (47, 22), (48, 22),
              (51, 25), (52, 25), (51, 26), (55, 26), (56, 26), (45, 36),
              (46, 36), (47, 36), (45, 37), (48, 40), (49, 40), (49, 41),
              (42, 40), (43, 40), (56, 36), (7, 4), (8, 4), (8, 5), (4, 8))
    m.furnish("rack", (5, 38), (5, 39), (15, 35), (15, 36), (56, 21), (56, 22))
    m.furnish("desk", (10, 37), (11, 37), (12, 37), (8, 41), (9, 41), (50, 4))
    m.furnish("rubble", (3, 28), (4, 30), (5, 33), (24, 40), (20, 41),
              (28, 38), (29, 37), (33, 33), (46, 41), (42, 14))
    for x, y, kind in [
        (51, 8, "Knife"), (48, 5, "Barrel"), (41, 5, "Barrel"), (36, 9, "Gun"),
        (31, 10, "Barrel"), (21, 6, "Grenade"), (15, 9, "Heal"), (9, 19, "Barrel"),
        (12, 25, "Barrel"), (4, 27, "Heal"), (6, 40, "Gun"), (14, 38, "Heal"),
        (20, 34, "Grenade"), (29, 39, "Barrel"), (33, 37, "Barrel"), (47, 41, "Knife"),
        (43, 35, "Heal"), (55, 35, "Gun"), (57, 33, "Heal"), (50, 28, "Barrel"),
        (54, 21, "Grenade"), (47, 16, "Barrel"), (40, 30, "Barrel"), (43, 15, "Heal"),
        (32, 17, "Heal"), (30, 25, "Grenade"), (7, 7, "Barrel")]:
        m.item(x, y, kind)
    posts = {(38, 4), (19, 8), (17, 24), (21, 40), (47, 19), (41, 23), (28, 22)}
    for x, y, facing in [(38, 4, "left"), (33, 10, "right"), (19, 8, "up"),
                         (9, 22, "up"), (17, 24, "up"), (14, 35, "left"),
                         (21, 40, "right"), (33, 34, "right"), (50, 36, "left"),
                         (47, 19, "down"), (54, 27, "right"), (41, 23, "up"),
                         (33, 18, "right"), (28, 22, "down"), (4, 10, "right")]:
        m.guard(x, y, facing, static=(x, y) in posts)
    for x, y, facing in [(28, 7, "right"), (15, 19, "down"), (22, 35, "down"),
                         (44, 39, "up"), (50, 17, "down"), (39, 26, "up")]:
        m.guard(x, y, facing)
    m.turret(18, 18)
    m.turret(26, 39)
    m.turret(48, 24)
    for x, y in [(34, 9), (32, 9), (33, 9), (30, 3), (31, 3), (18, 9), (12, 19),
                 (13, 19), (17, 20), (17, 21), (11, 24), (24, 34), (25, 39), (27, 39),
                 (29, 36), (29, 35), (34, 35), (42, 28), (42, 29), (56, 23), (56, 24)]:
        m.spike(x, y, x % 3 != 0)
    m.routes = [
        [(41, 6), (36, 9), (29, 9), (15, 9), (16, 15), (9, 16), (4, 16),
         (4, 27), (4, 35), (8, 39), (14, 38), (11, 30), (12, 25), (23, 23),
         (31, 21), (29, 14), (15, 9), (12, 9), (5, 5)],
        [(51, 15), (55, 17), (55, 28), (52, 34), (45, 39), (32, 39), (30, 32),
         (21, 33), (16, 37), (8, 39), (14, 38), (23, 33), (30, 29), (31, 21),
         (23, 23), (14, 25), (8, 24), (8, 13), (5, 5)],
    ]


def laboratory(m):
    m.hints = ("Recover both seals: W and E", "Gold: east isolation ward", "Silver: west specimen vault")
    # The two wings mirror the two halves of the interlock, but carry different risks.
    # Both outer loops are usable before the first key, and each seal opens a bypass.
    m.room("Decontamination", "gate", 25, 41, 40, 49)
    m.hero(32, 47)
    m.wall(25, 47, 28, 49, 1)
    m.wall(37, 47, 40, 49, 1)
    m.rect(28, 39, 37, 41)
    m.room("Triage", "medical", 11, 37, 21, 47)
    m.rect(21, 44, 25, 45)
    m.wall(11, 37, 13, 39, 1)
    m.wall(17, 43, 19, 43, 1)
    m.room("Failed cultures", "lab", 3, 25, 11, 34)
    m.path((7, 33), (7, 42), (11, 42))
    m.room("West specimen vault", "lab", 3, 10, 13, 20)
    m.wall(3, 10, 5, 12, 1)
    m.wall(11, 18, 13, 20, 1)
    m.rect(5, 20, 6, 25)
    m.item(7, 14, "SilverKey")
    m.room("Vivarium", "yard", 15, 23, 22, 33)
    m.rect(11, 29, 15, 30)
    m.rect(17, 33, 18, 37)
    m.path((18, 23), (18, 15), (13, 15))
    m.wall(17, 26, 19, 28, 3)
    m.room("Sample archive", "archive", 17, 4, 25, 11)
    m.path((8, 10), (8, 6), (17, 6))
    m.rect(20, 11, 21, 23)
    m.wall(20, 13, 20, 14, 1)
    m.room("Cold storage", "tunnel", 3, 3, 5, 7)
    m.rect(5, 5, 8, 5)
    m.room("Observation deck", "office", 28, 6, 38, 13)
    m.rect(25, 8, 28, 9)
    m.rect(30, 4, 36, 5)
    m.wall(32, 9, 34, 10, 1)
    m.path((21, 19), (24, 19), (24, 13), (28, 13), width=1)
    m.door(24, 16, "silver")
    # East: rotated dog-leg greenhouse, skylit upper ward and a concealed pharmacy.
    m.room("Power relay", "machine", 43, 3, 53, 11)
    m.rect(38, 8, 43, 9)
    m.wall(43, 3, 45, 5, 1)
    m.room("Incubator", "lab", 47, 15, 61, 21)
    m.rect(50, 11, 51, 15)
    m.path((53, 6), (59, 6), (59, 15))
    m.wall(53, 17, 55, 19, 1)
    m.room("East isolation ward", "cell", 53, 25, 62, 36)
    m.rect(58, 21, 59, 25)
    m.wall(56, 28, 56, 32, 1)
    m.wall(60, 34, 62, 36, 1)
    m.item(60, 30, "GoldKey")
    m.room("Waste treatment", "machine", 44, 39, 57, 47)
    m.rect(55, 36, 56, 39)
    m.rect(40, 43, 44, 44)
    m.wall(47, 42, 48, 45, 4)
    m.wall(52, 40, 53, 43, 4)
    m.room("Abandoned annex", "tunnel", 43, 25, 49, 33)
    m.rect(49, 27, 53, 28)
    m.rect(47, 21, 48, 25)
    m.rect(46, 33, 46, 39)
    m.door(46, 36)
    m.path((43, 31), (41, 31), (41, 37), (37, 37), (37, 40), width=1)
    m.door(41, 35)
    m.room("Pharmacy", "medical", 60, 41, 63, 46)
    m.rect(57, 45, 60, 45)
    # The specimen cage sits between opposed, staggered airlocks. The plinth blocks
    # a direct run from either door. The broken side faces shelter two recovery items.
    m.room("Experiment zero", "lab", 26, 19, 39, 33)
    for x1, y1, x2, y2 in [(26, 19, 28, 21), (37, 19, 39, 21),
                            (26, 31, 28, 33), (37, 31, 39, 33),
                            (31, 23, 34, 23), (31, 29, 34, 29)]:
        m.wall(x1, y1, x2, y2, 1)
    m.rect(32, 13, 32, 19)
    m.rect(33, 33, 33, 39)
    m.door(32, 15)
    m.door(32, 18, "silver")
    m.door(33, 37, "silver")
    m.door(33, 34)
    m.exit(33, 26)
    m.sign(32, 42, "DUAL SEAL")
    m.sign(16, 36, "VAULT   N")
    m.sign(7, 9, "SILVER")
    m.sign(33, 5, "OBSERVATION")
    m.sign(56, 24, "ISOLATION")
    m.sign(49, 38, "GOLD   N")
    m.sign(7, 24, "BREACH")
    m.furnish("desk", (30, 44), (31, 44), (34, 44), (35, 44), (19, 46), (20, 46),
              (10, 18), (11, 17), (29, 8), (30, 8), (36, 8), (37, 8), (54, 26))
    m.furnish("bed", (11, 40), (13, 46), (15, 46), (16, 38), (18, 38), (20, 38),
              (54, 31), (54, 33), (57, 28), (57, 32), (62, 26), (62, 30), (63, 41))
    m.furnish("rack", (4, 4), (17, 5), (18, 5), (19, 5), (20, 5), (19, 8),
              (19, 9), (22, 8), (22, 9), (9, 12), (10, 12), (11, 12), (60, 41), (60, 42))
    m.furnish("tank", (5, 27), (6, 27), (7, 27), (9, 33), (10, 33),
              (5, 15), (5, 16), (9, 15), (9, 16), (12, 14), (12, 16),
              (49, 17), (50, 17), (51, 17), (57, 19), (58, 19), (59, 19),
              (48, 40), (49, 40), (55, 44), (56, 44), (29, 24), (29, 28), (36, 24), (36, 28))
    m.furnish("machine", (26, 41), (39, 41), (32, 4), (33, 4), (34, 4),
              (45, 10), (46, 10), (48, 6), (49, 6), (50, 6), (52, 8), (52, 9),
              (47, 29), (47, 30), (49, 43), (51, 43), (28, 26), (37, 26), (30, 30), (35, 22))
    m.furnish("plant", (21, 27), (20, 30), (16, 32), (16, 25), (18, 24),
              (3, 29), (4, 29), (4, 33), (49, 32), (61, 15))
    m.furnish("rubble", (11, 27), (8, 29), (9, 30), (3, 32), (7, 34), (13, 44),
              (43, 26), (44, 26), (45, 27), (44, 32), (48, 32), (49, 31), (58, 35), (59, 35))
    m.furnish("crate", (35, 47), (36, 47), (20, 42), (24, 4), (25, 4), (46, 46),
              (55, 40), (56, 40), (57, 40), (57, 41), (60, 46))
    for x, y, kind in [
        (28, 45, "Knife"), (37, 44, "Gun"), (12, 45, "Heal"), (20, 39, "Heal"),
        (9, 28, "Barrel"), (4, 31, "Grenade"), (17, 31, "Barrel"), (21, 25, "Gun"),
        (8, 19, "Heal"), (12, 11, "Barrel"), (3, 6, "Gun"), (5, 3, "Heal"),
        (18, 10, "Grenade"), (24, 6, "Heal"), (30, 12, "Knife"), (35, 6, "Barrel"),
        (47, 8, "Barrel"), (51, 5, "Barrel"), (59, 10, "Heal"), (50, 19, "Barrel"),
        (60, 17, "Grenade"), (54, 30, "Heal"), (59, 33, "Knife"), (44, 30, "Gun"),
        (48, 26, "Barrel"), (45, 41, "Barrel"), (54, 46, "Grenade"), (62, 42, "Heal"),
        (61, 45, "Gun"), (27, 27, "Heal"), (38, 25, "Heal")]:
        m.item(x, y, kind)
    posts = {(15, 40), (10, 26), (4, 17), (23, 7), (29, 11), (60, 20),
             (54, 35), (45, 31), (47, 41), (30, 22), (35, 30)}
    for x, y, facing in [(15, 40, "up"), (20, 45, "up"), (10, 26, "down"),
                         (15, 24, "down"), (22, 32, "left"), (4, 17, "right"),
                         (11, 13, "up"), (23, 7, "down"), (29, 11, "left"),
                         (36, 10, "right"), (46, 5, "right"), (60, 20, "right"),
                         (52, 18, "left"), (54, 35, "right"), (58, 29, "up"),
                         (45, 31, "right"), (47, 41, "left"), (53, 45, "right"),
                         (30, 22, "left"), (35, 30, "right")]:
        m.guard(x, y, facing, static=(x, y) in posts)
    for x, y, facing in [(18, 42, "left"), (7, 32, "left"), (10, 15, "down"),
                         (21, 6, "right"), (33, 12, "left"), (51, 9, "right"),
                         (55, 33, "up"), (50, 46, "up"), (32, 25, "right")]:
        m.guard(x, y, facing)
    m.turret(21, 29)
    m.turret(56, 16)
    m.turret(44, 47)
    for x, y in [(17, 44), (18, 44), (3, 26), (3, 27), (16, 27), (16, 28),
                 (11, 16), (4, 20), (9, 10), (22, 4), (23, 4), (31, 9),
                 (35, 10), (53, 10), (54, 16), (55, 16), (54, 20), (55, 20),
                 (57, 30), (57, 31), (52, 44), (53, 44), (32, 24), (33, 28)]:
        m.spike(x, y, True)
    m.routes = [
        [(16, 45), (7, 42), (6, 33), (5, 24), (7, 14), (8, 6), (24, 6),
         (32, 12), (38, 8), (51, 9), (59, 10), (60, 17), (59, 25), (60, 30),
         (54, 30), (48, 28), (46, 36), (46, 41), (37, 44), (33, 37), (33, 34),
         (31, 31), (30, 27), (33, 26)],
        [(37, 44), (45, 43), (45, 46), (54, 46), (56, 38), (59, 33), (60, 30),
         (54, 30), (45, 30), (41, 35), (37, 40), (25, 45), (17, 39), (17, 31),
         (17, 25), (18, 20), (7, 14), (18, 15), (21, 19), (24, 16), (32, 13),
         (32, 15), (32, 18), (35, 21), (34, 25), (33, 26)],
    ]


