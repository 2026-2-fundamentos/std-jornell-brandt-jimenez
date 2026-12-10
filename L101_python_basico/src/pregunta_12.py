def pregunta_12():
    """
    Para cada letra de la primera columna (`letter`), sume todos los valores
    numéricos de los pares `clave:valor` de la quinta columna (`metrics`).
    Retorne un diccionario `{letra: suma}` con las letras en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"A": 177, "B": 187, "C": 114, ...}
    """

    import gzip

    sums = {}
    with gzip.open("data/data.csv.gz", "rt") as file:
        for line in file:
            line = line.rstrip("\n")
            if not line:
                continue
            columns = line.split("\t")
            letter = columns[0]
            metrics = columns[4]
            total = 0
            for pair in metrics.split(","):
                total += int(pair.split(":")[1])
            sums[letter] = sums.get(letter, 0) + total
    return {letter: sums[letter] for letter in sorted(sums)}
