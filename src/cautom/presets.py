
"""
Built-in pattern library for cautom.

Each pattern uses:
O = Alive cell
. = Dead cell
"""

PRESETS = [
    {
        "name": "Block",
        "category": "Still Life",
        "description": "A stable 2x2 square that never changes.",
        "pattern": [
            "OO",
            "OO",
        ],
    },
    {
        "name": "Beehive",
        "category": "Still Life",
        "description": "A stable six-cell honeycomb arrangement.",
        "pattern": [
            ".OO.",
            "O..O",
            ".OO.",
        ],
    },
    {
        "name": "Loaf",
        "category": "Still Life",
        "description": "A stable seven-cell pattern.",
        "pattern": [
            ".OO.",
            "O..O",
            ".O.O",
            "..O.",
        ],
    },
    {
        "name": "Blinker",
        "category": "Oscillator",
        "description": "A three-cell oscillator with period 2.",
        "pattern": [
            "OOO",
        ],
    },
    {
        "name": "Toad",
        "category": "Oscillator",
        "description": "A six-cell oscillator with period 2.",
        "pattern": [
            ".OOO",
            "OOO.",
        ],
    },
    {
        "name": "Beacon",
        "category": "Oscillator",
        "description": "A four-by-four oscillator with period 2.",
        "pattern": [
            "OO..",
            "OO..",
            "..OO",
            "..OO",
        ],
    },
    {
        "name": "Glider",
        "category": "Spaceship",
        "description": "A five-cell pattern that travels diagonally.",
        "pattern": [
            ".O.",
            "..O",
            "OOO",
        ],
    },
    {
        "name": "Lightweight Spaceship",
        "category": "Spaceship",
        "description": "A pattern that moves horizontally across the grid.",
        "pattern": [
            ".O..O",
            "O....",
            "O...O",
            "OOOO.",
        ],
    },
]
