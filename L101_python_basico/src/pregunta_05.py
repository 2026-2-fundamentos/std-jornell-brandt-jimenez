def pregunta_05():
    """
    Para cada letra de la primera columna (`letter`), encuentre el valor
    máximo y el valor mínimo de la segunda columna (`value`). Retorne una lista
    de tuplas `(letra, máximo, mínimo)` ordenada alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 9, 2), ("B", 9, 1), ...]
    """

    import gzip

    values = {}
    with gzip.open("data/data.csv.gz", "rt") as file:
        for line in file:
            line = line.rstrip("\n")
            if not line:
                continue
            columns = line.split("\t")
            letter = columns[0]
            value = int(columns[1])
            if letter not in values:
                values[letter] = [value, value]
            else:
                values[letter][0] = max(values[letter][0], value)
                values[letter][1] = min(values[letter][1], value)
    return [(letter, values[letter][0], values[letter][1]) for letter in sorted(values)]
