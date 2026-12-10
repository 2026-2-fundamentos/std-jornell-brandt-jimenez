def pregunta_11():
    """
    La cuarta columna (`codes`) contiene letras minúsculas separadas por
    comas. Para cada una de esas letras, sume los valores de la segunda
    columna (`value`) de los registros en los que aparece. Retorne un
    diccionario `{letra: suma}` con las letras en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"a": 122, "b": 49, "c": 91, ...}
    """

    import gzip

    sums = {}
    with gzip.open("data/data.csv.gz", "rt") as file:
        for line in file:
            line = line.rstrip("\n")
            if not line:
                continue
            columns = line.split("\t")
            value = int(columns[1])
            for letter in columns[3].split(","):
                sums[letter] = sums.get(letter, 0) + value
    return {letter: sums[letter] for letter in sorted(sums)}
