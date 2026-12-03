# inbreeding-calculator
Inbreeding Coefficient Calculator for Pedigrees in Python

* [View on PyPi](https://pypi.org/project/inbreeding-calculator/)
* [View on GitHub](https://github.com/Owen-Dechow/inbreeding-calculator/)

## Installation

```
pip install inbreeding-calculator
```

## How to use

1. Create a python dictionary containing a pedigree.
    ```python
    # Pedigree example with 0.25 inbreeding coefficient (25%)
    pedigree = {
        "sire": {
            "sire": None,
            "dam": None,
            "id": "2834",
        },
        "dam": {
            "sire": {
                "sire": None,
                "dam": None,
                "id": "2834",
            },
            "dam": None,
            "id": "781",
        },
        "id": "622",
    }
    ```
    All animals in pedigree must have a unique id. If the sire/dam of an animal is unknown the value can be set to `None` or the key can be omitted all together.

2. Import the `InbreedingCalculator`.
    ```python
    from inbreeding_calculator import InbreedingCalculator
    ```

3. Create an instance of the `InbreedingCalculator` class and load the pedigree.
    ```python
    calculator = InbreedingCalculator(pedigree)
    ```
    or
    ```python
    calculator = InbreedingCalculator()
    calculator.pedigree = pedigree
    ```


4. Configure Calculator
   
    If you used keys other than `sire`, `dam` & `id` ensure you configure your `InbreedingCalculator` object for them.
    ```python
    pedigree = {
    "Father": None,
    "Mother": None,
    "Name": "Billy"
    }
    
    calculator = InbreedingCalculator(pedigree, "Father", "Mother", "Name")
    ```
    or
    ```python
    calculator = InbreedingCalculator(pedigree)
    calculator.sire_key = "Father"
    calculator.dam_key = "Mother"
    calculator.id_key = "Name"
    ```

    
5. Use the `get_coefficient` method to find the inbreeding percentage
    ```python
    pedigree = {
        "sire": {
            "sire": None,
            "dam": None,
            "id": "2834",
        },
        "dam": {
            "sire": {
                "sire": None,
                "dam": None,
                "id": "2834",
            },
            "dam": None,
            "id": "781",
        },
        "id": "622",
    }
    
    calculator = InbreedingCalculator(pedigree)
    ic = calculator.get_coefficient()
    print(f"Inbreeding Coefficient: {ic} ({ic * 100}%)")
    ```
    
    Output
    ```sh
    Inbreeding Coefficient: 0.25 (25.0%)
    ````

6. Reuse one calculator for many pedigrees

    Each calculator caches every animal it has seen, by id, and reuses those results for later pedigrees. To calculate many animals from the same herd or breed, load each pedigree into the same calculator:
    ```python
    calculator = InbreedingCalculator()

    for pedigree in pedigrees:
        calculator.pedigree = pedigree
        print(pedigree["id"], calculator.get_coefficient())
    ```
    Animals already in the cache are not read again, so each pedigree only adds the animals that are new.

    Because the cache is keyed by id, an id must always mean the same animal with the same parents for as long as the calculator is used. The parents recorded the first time an id is seen are kept. To calculate pedigrees whose ids may clash, or where an animal's parents have changed, create a new `InbreedingCalculator`.

## How it works

The coefficient is calculated with the recursive kinship (coancestry) method, which gives the same result as Wright's path method without listing every path:

- F(x) = f(sire, dam), or 0 if either parent is unknown
- f(a, a) = (1 + F(a)) / 2
- f(a, b) = (f(sire of a, b) + f(dam of a, b)) / 2, where `a` is not an ancestor of `b`

Each pair of animals is worked out once, so the time grows with the number of related animals rather than the number of paths. Pedigrees that are hundreds of generations deep take milliseconds.

All arithmetic uses exact fractions, and the result is rounded to a `float` only once, at the end. `get_coefficient` returns `0` when the animal is not inbred.

- If an animal appears more than once in a pedigree, a parent given in any of its appearances is used.
- A pedigree in which an animal is its own ancestor raises `ValueError`.

**If you use this code please give proper credit.**


**Thank you, [Owen Dechow](https://github.com/Owen-Dechow)!**
