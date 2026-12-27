# Scrivenhold dalle tavole (cortile escluso): carica le parti e registra i pezzi. Eseguito da build.py dopo le altre
# registrazioni, cosi' i semi dei pezzi di altri non si spostano e build.py cambia di una riga sola.
for part in ("rites202.py", "trades197.py", "goods199.py", "lampstairs4.py", "cartai3a.py", "cartai3b.py", "negozi1.py", "angoli3.py",
             "muri5.py", "west_index.py", "west_cloister.py", "west_scholars.py", "west_bookmarket.py", "west_foundry.py", "west_mill.py"):
    exec(compile(open(f"{HERE}/{part}").read(), part, "exec"), globals())
def scrivenhold_tuft(fn):                                                                          # il kit vuole l'erba come prima superficie
    def build_one(R):
        mb, boxes = fn(R); hidden_tuft(mb, R, 0, -.2)
        return mb, boxes
    return build_one

for _d in (RITES202, TRADES197, GOODS199, LAMPSTAIRS4, CARTAI3A, CARTAI3B, NEGOZI1, ANGOLI3, MURI5,
           WEST_INDEX, WEST_CLOISTER, WEST_SCHOLARS, WEST_BOOKMARKET, WEST_FOUNDRY, WEST_MILL):
    ALL.update({k: scrivenhold_tuft(f) for k, f in _d.items()}); BARE.update(_d)                                                                # su selciato: niente erba ai piedi
