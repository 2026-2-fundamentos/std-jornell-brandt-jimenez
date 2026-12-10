def pregunta_09():
    """
    Cuente cuántas veces aparece cada clave en la quinta columna (`metrics`)
    de todo el archivo. Retorne un diccionario `{clave: cantidad}` con las
    claves en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"aaa": 13, "bbb": 16, "ccc": 23, ...}
    """

    import gzip

    counts = {}
    with gzip.open("data/data.csv.gz", "rt") as file:
        for line in file:
            line = line.rstrip("\n")
            if not line:
                continue
            metrics = line.split("\t")[4]
            for pair in metrics.split(","):
                key = pair.split(":")[0]
                counts[key] = counts.get(key, 0) + 1
    return {key: counts[key] for key in sorted(counts)}
