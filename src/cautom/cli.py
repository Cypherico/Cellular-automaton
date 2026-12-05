import random
import time
import sys

try:
    import termios
except ImportError:
    termios = None

from rich.live import Live
from rich.text import Text
from rich.panel import Panel
from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table
from .presets import PRESETS
import argparse

console = Console()

#Setup arguments for argparser
parser = argparse.ArgumentParser(description="A visual cellular automaton simulator")
parser.add_argument("--seed", help='Specify seed', type=int)
parser.add_argument("--prob", help='Specify the probability that each cell is alive (from 1-100)', type=int)
parser.add_argument("--infinite", action='store_true', help='Generate new seed on complete death')
parser.add_argument("--customrules", help="Specify custom game rules (B##/S##)", type=str)
parser.add_argument('--customcolors', help='Specify custom colours for living and dead cells', type=str)
parser.add_argument('--randomcolors', action='store_true', help='Make alive cells generate with random colors')
parser.add_argument('--age', action='store_true', help='Darken colours of cells as they get older')
parser.add_argument("--library", action="store_true", help="Open the interactive pattern preset library")
parser.add_argument("--boundary", choices=["dead", "wrap"], default="dead", help="Set boundary behaviour: dead (default) or wrap")


args=parser.parse_args()

_saved_settings = None
_terminal_fd = None


def save_terminal_settings():
    global _saved_settings, _terminal_fd

    if termios is None:
        return

    try:
        if not sys.stdin.isatty():
            return

        _terminal_fd = sys.stdin.fileno()
        _saved_settings = termios.tcgetattr(_terminal_fd)

    except (OSError, ValueError, termios.error):
        _saved_settings = None
        _terminal_fd = None

    return _saved_settings


def disable_echo():
    if termios is None or _saved_settings is None:
        return

    try:
        new_attr = termios.tcgetattr(_terminal_fd)
        new_attr[3] &= ~termios.ECHO
        termios.tcsetattr(_terminal_fd, termios.TCSANOW, new_attr)

    except (OSError, ValueError, termios.error):
        pass


def restore_terminal_settings():
    global _saved_settings, _terminal_fd

    if termios is None or _saved_settings is None:
        return

    try:
        termios.tcsetattr(
            _terminal_fd,
            termios.TCSADRAIN,
            _saved_settings
        )

    except (OSError, ValueError, termios.error):
        pass

    finally:
        _saved_settings = None
        _terminal_fd = None


def render_preset_preview(pattern):
    """Render a small visual preview of a preset."""
    preview = Text()

    for row in pattern:
        for cell in row:
            if cell == "O":
                preview.append("██", style="bright_green")
            else:
                preview.append("  ")
        preview.append("\n")

    return preview


def choose_preset():
    """Display the preset library and let the user select a pattern."""

    console.clear()

    console.print(
        Panel(
            "[bold cyan]Welcome to the Pattern Library![/bold cyan]\n"
            "Choose a predefined cellular automaton pattern to simulate.",
            title="cautom",
            border_style="cyan"
        )
    )

    table = Table(
        title="Available Patterns",
        show_lines=True
    )

    table.add_column("#", style="bold cyan", justify="center", no_wrap=True)
    table.add_column("Pattern", style="bold white")
    table.add_column("Category", style="yellow")
    table.add_column("Description", max_width=38)
    table.add_column("Preview", justify="center")

    for index, preset in enumerate(PRESETS, start=1):
        table.add_row(
            str(index),
            preset["name"],
            preset["category"],
            preset["description"],
            render_preset_preview(preset["pattern"])
        )

    console.print(table)

    choices = [str(i) for i in range(1, len(PRESETS) + 1)]
    choices.append("q")

    selection = Prompt.ask(
        "\n[bold cyan]Select a pattern[/bold cyan] (or q to quit)",
        choices=choices,
        default="q"
    )

    if selection == "q":
        console.print("[yellow]Pattern selection cancelled.[/yellow]")
        return None

    selected = PRESETS[int(selection) - 1]

    console.print(
        f"\n[bold green]Selected: {selected['name']}[/bold green]"
    )
    console.print(selected["description"])

    return selected


def place_preset(grid, preset):
    """Place a selected pattern at the centre of the grid."""

    pattern = preset["pattern"]

    grid_rows = len(grid)
    grid_columns = len(grid[0]) if grid else 0

    pattern_rows = len(pattern)
    pattern_columns = max(len(row) for row in pattern)

    # Leave a one-cell border for the simulation engine.
    if pattern_rows > grid_rows - 2 or pattern_columns > grid_columns - 2:
        console.print(
            "[bold red]Terminal too small to display this pattern. "
            "Please increase your terminal size.[/bold red]"
        )
        sys.exit(1)

    start_row = (grid_rows - pattern_rows) // 2
    start_column = (grid_columns - pattern_columns) // 2

    for row_index, row in enumerate(pattern):
        for column_index, cell in enumerate(row):
            if cell == "O":
                grid[start_row + row_index][start_column + column_index] = 1

def get_random_seed(seed):
    if args.seed and seed is not None:
        return args.seed
    return random.randint(0, 10000000000000)


def get_living_probability():
    if args.prob:
        return args.prob
    return random.randint(35, 65)


def populate_random_grid(grid, rows, columns, living_probability):
    if args.boundary == "wrap":
        x_range = range(rows)
        y_range = range(columns)
    else:
        x_range = range(1, rows-1)
        y_range = range(1, columns-1)

    for x in x_range:
        for y in y_range:
            state = random.randint(1, 100)
            if state <= living_probability:
                grid[x][y] = 1


def get_rules():
    birth = [3]
    survive = [2, 3]

    if args.customrules:
        try:
            rules_raw = args.customrules.upper().split("/S")
            birth = [int(n) for n in rules_raw[0][1:]]
            survive = [int(n) for n in rules_raw[1]]
        except Exception:
            print("Invalid custom rule format. Use B##/S## (example: B3/S23)")
            sys.exit(1)

    return birth, survive


def get_colours():
    if args.customcolors:
        try:
            colours_raw = args.customcolors.upper().split('/D')
            alive_colour_str = colours_raw[0][1:]
            dead_colour_str = colours_raw[1]

            alive_colour = [
                int(alive_colour_str[0:3]),
                int(alive_colour_str[3:6]),
                int(alive_colour_str[6:9])
            ]

            dead_colour = [
                int(dead_colour_str[0:3]),
                int(dead_colour_str[3:6]),
                int(dead_colour_str[6:9])
            ]

        except Exception:
            print("Invalid custom rule format. Use ARRRGGGBBB/DRRRGGGBBB")
            sys.exit(1)
    else:
        alive_colour = [0, 84, 81]
        dead_colour = [140, 3, 3]

    return alive_colour, dead_colour


def init_grid(seed, preset=None):
    columns = max((console.size.width - 4) // 2, 3)
    rows = max(console.size.height - 4, 3)

    random_seed = get_random_seed(seed)
    living_probability = get_living_probability()

    print(random_seed)
    random.seed(random_seed)

    grid = [[0 for _ in range(columns)] for _ in range(rows)]

    if preset is None:
        populate_random_grid(grid, rows, columns, living_probability)
    else:
        place_preset(grid, preset)

    birth, survive = get_rules()
    alive_colour, dead_colour = get_colours()

    return rows, columns, grid, birth, survive, alive_colour, dead_colour


def sum_surrounding(grid, x, y, boundary="dead"):
    rows = len(grid)
    columns = len(grid[0])

    if boundary == "wrap":
        neighbours = (
            grid[(x + 1) % rows][y],
            grid[(x - 1) % rows][y],
            grid[x][(y + 1) % columns],
            grid[x][(y - 1) % columns],
            grid[(x + 1) % rows][(y + 1) % columns],
            grid[(x + 1) % rows][(y - 1) % columns],
            grid[(x - 1) % rows][(y + 1) % columns],
            grid[(x - 1) % rows][(y - 1) % columns]
        )
    else:
        neighbours = (
            grid[x+1][y],
            grid[x-1][y],
            grid[x][y+1],
            grid[x][y-1],
            grid[x+1][y+1],
            grid[x+1][y-1],
            grid[x-1][y+1],
            grid[x-1][y-1]
        )

    return sum(cell != 0 for cell in neighbours)


def update_array(grid, rows, columns, birth, survive, boundary="dead"):
    new_grid = [row[:] for row in grid]

    if boundary == "wrap":
        x_range = range(rows)
        y_range = range(columns)
    else:
        x_range = range(1, rows-1)
        y_range = range(1, columns-1)

    for x in x_range:
        for y in y_range:

            neighbours = sum_surrounding(grid, x, y, boundary)

            if grid[x][y] == 0 and neighbours in birth:
                new_grid[x][y] = 1
            elif grid[x][y] != 0 and neighbours in survive:
                new_grid[x][y] += 1
            else:
                new_grid[x][y] = 0

    return new_grid


def render_grid(grid, alive_colours, dead_colours):
    text = Text()

    for row in grid:
        for cell in row:
            if cell and not args.randomcolors:
                if args.age:
                    text.append("██", style=f"rgb({max(alive_colours[0] - cell * 20, 0)},{max(alive_colours[1] - cell * 20, 0)},{max(alive_colours[2] - cell * 20, 0)})")
                else:
                    text.append("██", style=f"rgb({alive_colours[0]},{alive_colours[1]},{alive_colours[2]})")
            elif cell and args.randomcolors:
                text.append("██", style=f"rgb({random.randint(0, 255)},{random.randint(0, 255)},{random.randint(0, 255)})")
            else:
                text.append("██", style=f"rgb({dead_colours[0]},{dead_colours[1]},{dead_colours[2]})")
        text.append("\n")
    return Panel(text, title="Game of Life", border_style="cyan")

def main():
    preset = choose_preset() if args.library else None

    if args.library and preset is None:
        return

    rows, columns, grid, birth, survive, alive_colours, dead_colours = init_grid(
        None, preset
    )

    save_terminal_settings()
    disable_echo()

    try:
        with Live(
            render_grid(grid, alive_colours, dead_colours),
            refresh_per_second=20,
            screen=True
        ) as live:

            while True:
                time.sleep(0.2)

                grid = update_array(grid, rows, columns, birth, survive, args.boundary)

                live.update(render_grid(grid, alive_colours, dead_colours))

                alive = sum(cell != 0 for row in grid for cell in row)

                if alive <= 1 and args.infinite:
                    rows, columns, grid, birth, survive, alive_colours, dead_colours = init_grid(True, preset)
                    time.sleep(1)

    except KeyboardInterrupt:
        pass

    finally:
        restore_terminal_settings()


if __name__ == '__main__':
    main()
