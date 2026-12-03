"""
inbreeding_calculator.py

Calculate the inbreeding coefficient of a pedigree in Python.

The coefficient is computed with the recursive kinship (coancestry) method,
which gives the same result as Wright's path method without enumerating
paths:

    F(x)    = f(sire(x), dam(x))          (0 if either parent is unknown)
    f(a, a) = (1 + F(a)) / 2
    f(a, b) = (f(sire(a), b) + f(dam(a), b)) / 2
              where a is not an ancestor of b, and f(unknown, _) = 0

All arithmetic is exact (fractions.Fraction); the result is rounded to a
float once, at the end.

Results are cached on the calculator by animal id and reused across
pedigrees, so an id must always refer to the same animal with the same
parents for the lifetime of a calculator.
"""

from fractions import Fraction

_HALF = Fraction(1, 2)


class InbreedingCalculator:
    def __init__(
        self,
        pedigree: dict = {},
        sire_key: str = "sire",
        dam_key: str = "dam",
        id_key: str = "id",
    ):
        self.pedigree = pedigree
        self.sire_key = sire_key
        self.dam_key = dam_key
        self.id_key = id_key

        # Cache shared by every pedigree loaded into this calculator.
        self._parents = {}  # id -> [sire_id, dam_id]
        self._order = {}  # id -> position; parents come before offspring
        self._kinship_cache = {None: Fraction(0)}  # (id, id) -> kinship

    def get_coefficient(self) -> float:
        """Get the inbreeding coefficient of the loaded pedigree"""
        new_parents = self._collect_parents(self.pedigree)
        self._extend_order(new_parents)
        self._parents.update(new_parents)

        sire, dam = self._parents[self.pedigree[self.id_key]]
        coefficient = self._kinship(sire, dam)
        return float(coefficient) if coefficient else 0

    def _collect_parents(self, pedigree):
        """Flatten the animals of the pedigree that are not cached yet into
        {id: [sire_id, dam_id]}.

        Animals already cached keep their cached parents and their ancestry
        is not read again. An animal may appear several times in the nested
        pedigree; a parent known in any of its appearances is used.
        """
        SK, DK, IK = self.sire_key, self.dam_key, self.id_key
        cached = self._parents
        parents = {}
        seen_nodes = set()
        stack = [pedigree]

        while stack:
            node = stack.pop()
            if id(node) in seen_nodes or node[IK] in cached:
                continue
            seen_nodes.add(id(node))

            sire = node[SK] if SK in node and node[SK] else None
            dam = node[DK] if DK in node and node[DK] else None
            known = parents.setdefault(node[IK], [None, None])

            if sire is not None:
                if known[0] is None:
                    known[0] = sire[IK]
                stack.append(sire)
            if dam is not None:
                if known[1] is None:
                    known[1] = dam[IK]
                stack.append(dam)

        return parents

    def _extend_order(self, parents):
        """Number the new animals after the cached ones, so that parents
        always come before their offspring."""
        order = self._order
        size_before = len(order)
        try:
            self._number_animals(parents, order)
        except ValueError:
            # Leave the cache as it was before this pedigree was loaded.
            for animal in list(order)[size_before:]:
                del order[animal]
            raise

    @staticmethod
    def _number_animals(parents, order):
        in_progress = set()

        for start in parents:
            if start in order:
                continue
            stack = [(start, False)]
            while stack:
                animal, expanded = stack.pop()
                if expanded:
                    in_progress.discard(animal)
                    order[animal] = len(order)
                    continue
                if animal in order:
                    continue
                if animal in in_progress:
                    raise ValueError(
                        f"Pedigree is cyclic: animal {animal!r} is its own ancestor"
                    )
                in_progress.add(animal)
                stack.append((animal, True))
                for parent in parents[animal]:
                    if parent is not None and parent not in order:
                        stack.append((parent, False))

    def _kinship(self, a, b):
        """Exact coefficient of kinship between animals a and b."""
        parents = self._parents
        order = self._order
        memo = self._kinship_cache

        def key(x, y):
            if x is None or y is None:
                return None
            # The later animal in the order cannot be an ancestor of the other.
            return (x, y) if order[x] >= order[y] else (y, x)

        start = key(a, b)
        stack = [start]

        while stack:
            pair = stack[-1]
            if pair in memo:
                stack.pop()
                continue

            x, y = pair
            sire, dam = parents[x]
            if x == y:
                deps = (key(sire, dam),)
            else:
                deps = (key(sire, y), key(dam, y))

            missing = [dep for dep in deps if dep not in memo]
            if missing:
                stack.extend(missing)
                continue

            stack.pop()
            if x == y:
                memo[pair] = (1 + memo[deps[0]]) * _HALF
            else:
                memo[pair] = (memo[deps[0]] + memo[deps[1]]) * _HALF

        return memo[start]
