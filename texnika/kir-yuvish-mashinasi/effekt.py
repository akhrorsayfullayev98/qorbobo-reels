def effekt(fx):
    S = fx.S
    fx.vish(S(3.6), 1.1, .04)
    for o in (22.85, 43.35, 49.62, 62.45):
        fx.vish(S(o) - .48)
    fx.shovqin(S(5.1), S(9.6), 500, 3200, .016)      # suv keladi
    fx.shovqin(S(10.9), S(18.4), 180, 900, .012)     # kir aylanadi
    fx.shovqin(S(16.6), S(18.9), 500, 3200, .014)    # nasos
    fx.motor(S(18.95), S(22.9))                      # siqish
    for i in range(4):                               # boltlar
        for j in range(3):
            fx.chiq(S(24.85) + i * .72 + .1 + j * .12, .05)
        fx.qosh(S(24.85) + i * .72 + .55, fx.nota((2093, 3136), .25, 18), .022)
    for o in (32.25, 38.6, 41.4, 54.5, 58.1, 63.0):
        fx.togri(S(o))
    for o in (42.1, 57.05, 59.0):
        fx.xato(S(o))
    for o in (44.45, 46.5, 47.95):
        fx.pop(S(o) - .05)
    for o, g in ((33.85, .08), (41.45, .12), (61.25, .12), (62.3, .06)):
        fx.chiq(S(o), g)
