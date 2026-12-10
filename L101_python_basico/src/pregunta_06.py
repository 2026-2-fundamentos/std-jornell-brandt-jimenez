def pregunta_06():
    """
    La quinta columna (`metrics`) contiene pares `clave:valor` separados por
    comas. Para cada clave, encuentre el valor mínimo y el valor máximo que
    aparecen en todo el archivo. Retorne una lista de tuplas
    `(clave, mínimo, máximo)` ordenada alfabéticamente por la clave.

    Observe que el orden es mínimo y luego máximo, al contrario de la
    pregunta 5.

    Ejemplo del formato de la respuesta:

        [("aaa", 1, 9), ("bbb", 1, 9), ...]
    """

    import gzip

    values = {}
    with gzip.open("data/data.csv.gz", "rt") as file:
        for line in file:
            line = line.rstrip("\n")
            if not line:
                continue
            metrics = line.split("\t")[4]
            for pair in metrics.split(","):
                key, value = pair.split(":")
                value = int(value)
                if key not in values:
                    values[key] = [value, value]
                else:
                    values[key][0] = min(values[key][0], value)
                    values[key][1] = max(values[key][1], value)
    return [(key, values[key][0], values[key][1]) for key in sorted(values)]
