# Registra i moduli delle tavole di estensione e di dettaglio di Eight Vales (in coda: i semi degli altri pezzi non cambiano).
for m_ in ("market", "retreat", "shopfronts", "tools", "nooks", "flora", "walls", "lower"):
    exec(compile(open(f"{HERE}/eight_{m_}.py").read(), f"eight_{m_}.py", "exec"), globals())
    ALL.update(globals()[f"EIGHT_{m_.upper()}"])
