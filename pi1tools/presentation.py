from dataclasses import dataclass, field

@dataclass
class Presentation:
    generators: list[int]
    relators: list[list[int]]
    names: dict[int, str] = {
        1: "a",
        2: "b",
        3: "c",
        4: "d",
        5: "e"
    }

    def __str__(self):
        return "< {gens} | {relators}>".format(gens = ', '.join(self.generators), relators = ', '.join(self.relators))