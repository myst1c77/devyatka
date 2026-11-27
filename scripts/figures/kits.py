"""Illustrated colour studies, with no third-party crests, logos or sponsors."""

# shirt, shorts, socks, secondary colour, trim, pattern
KITS = {}


def kit(ids, shirt, shorts, socks, second, trim, pattern="solid"):
    for key in ids.split():
        KITS[key] = (shirt, shorts, socks, second, trim, pattern)


kit("arsenal", "c92732", "f2e8d7", "c92732", "f3ebd9", "f8e8cc", "sleeves")
kit("brazil", "f1c532", "204d9d", "eee9d9", "206f47", "266a4e")
kit("argentina argentinaRetro", "e9e4d6", "26313c", "eee8da", "72b4cd", "344b60", "stripes")
kit("portugal", "a72135", "214d42", "ad1c2e", "22664b", "e6bd66")
kit("france franceRetro", "204b99", "e7decb", "b52d3a", "f4efdd", "c7353e")
kit("germany germanyRetro englandRetro", "eae6d9", "24252a", "e8e4d9", "27282c", "29292b")
kit("england", "efede4", "283951", "ebebe3", "303a54", "414c68")
kit("hungary benfica", "bd2e35", "eee5d5", "214c3d", "efe7d6", "ede5ce")
kit("slavia", "f0e9db", "ece5d8", "b4383f", "be3740", "b22e34", "half")
kit("poland", "eee9dc", "bd2934", "e9e5d6", "b92936", "c42e35")
kit("sweden ukraine", "eec546", "2a5595", "e2bd3e", "265591", "295789")
kit("hamburg madridRetro madrid", "f4efe2", "edebe0", "e9e4d7", "303240", "666171")
kit("uruguay city", "79c1d1", "27323a", "8cc9d7", "f5eee1", "ede8d7")
kit("flamengo milan", "b92a35", "e4decd", "27282b", "24252c", "26262b", "horiz")
KITS["milan"] = ("ba2736", "e8e2d6", "23242b", "242429", "27262a", "stripes")
kit("mexico cameroon", "237552", "c23939", "d5bc43", "d3b753", "f2c74c")
kit("netherlands netherlandsRetro", "ef7d32", "232a31", "e88534", "25282a", "25282a")
kit("newcastle juventus udinese", "eee8d6", "24272b", "22272c", "303034", "24242c", "stripes")
kit("spain", "c12737", "253957", "bc2936", "e9bd48", "e5bc4f")
kit("chelsea schalke", "2450aa", "2855a8", "ebe7d8", "eae9dc", "e3dcce")
kit("italy italyRetro", "245ca8", "f1e5cc", "28539c", "dedfd5", "f4ead6")
kit("liverpool", "c52d39", "bd2736", "bd3039", "eee2cd", "eee2cd")
kit("belgium", "b52b3c", "333138", "b52e39", "edc94a", "e3be50")
kit("roma", "8c293a", "f0e4c9", "8c293a", "efa23c", "f2ad4e")
kit("inter", "28579e", "272830", "27262a", "28272e", "293047", "stripes")
kit("sampdoria", "2255a1", "eeebde", "2959a2", "ebe7d9", "282839", "samp")
kit("korea", "d13b48", "2d3543", "cd3945", "333c48", "353843")
kit("wales", "b72739", "eae5d7", "bc3341", "328452", "eee5d6")
kit("united", "b92a36", "eae5d7", "262b30", "292b2d", "eee7d7")
kit("bulgaria", "eeeadd", "246a53", "b02d37", "377b5b", "317458")
kit("croatia", "efe9db", "eee6d9", "294c84", "c7323c", "284d87", "checks")
kit("celtic", "eeecdd", "e6e4d5", "2a7450", "347e54", "31855b", "horiz")
