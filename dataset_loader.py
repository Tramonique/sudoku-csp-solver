from pathlib import Path
from puzzles import parse_puzzle

DATASET_PATH = Path(__file__).resolve().parent / "data" / "puzzle_bank"

DIFFICULTIES = ("easy", "medium", "hard", "diabolical")


def load_puzzles(difficulty, count=50):

    if difficulty not in DIFFICULTIES:
        raise ValueError("Invalid difficulty level.")

    if count <= 0:
        raise ValueError("Count must be greater than zero.")

    file_path = DATASET_PATH / f"{difficulty}.txt"

    puzzles = []

    with open(file_path, "r", encoding="utf-8") as file:

        for line in file:
            puzzle_id, digits, rating = line.split()

            puzzles.append({
                "id": puzzle_id,
                "difficulty": difficulty,
                "rating": float(rating),
                "board": parse_puzzle(digits)
            })

            if len(puzzles) == count:
                break

    return puzzles

def load_all_puzzles(count_per_difficulty=50):

    all_puzzles = []

    for difficulty in DIFFICULTIES:
        all_puzzles.extend(
            load_puzzles(difficulty, count_per_difficulty)
        )

    return all_puzzles


if __name__ == "__main__":
    from sudoku import print_board, is_valid_board

    puzzles = load_all_puzzles(50)

    print("Total puzzles loaded:", len(puzzles))

    for puzzle in puzzles:
        print(
            puzzle["id"],
            puzzle["difficulty"],
            puzzle["rating"],
            "Valid:", is_valid_board(puzzle["board"])
        )

    print("\nFirst puzzle:")
    print_board(puzzles[0]["board"])