class Grid:
    def __init__(self, grid: list[list[int]]):
        self.grid = grid

        self.rows = self.grid.copy()
        self.columns = [[self.grid[row][col] for row in range(9)] for col in range(9)]
        self.boxes = [[self.grid[r][c] for r in range(box_row * 3, box_row * 3 + 3)
                      for c in range(box_col * 3, box_col * 3 + 3)]
                      for box_row in range(3) for box_col in range(3)]

    def display(self):
        for row in self.grid:
            print(" ".join(str(num) if num != 0 else "." for num in row))

    def get_row(self, row_index: int) -> list[int]:
        return self.rows[row_index]
    
    def get_column(self, col_index: int) -> list[int]:
        return self.columns[col_index]
    
    def get_box(self, box_index: int) -> list[int]:
        return self.boxes[box_index]
    
    def update_grid(self, row: int, col: int, number: int):
        self.grid[row][col] = number
        self.rows[row][col] = number
        self.columns[col][row] = number
        box_index = (row // 3) * 3 + (col // 3)
        box_row = row % 3
        box_col = col % 3
        self.boxes[box_index][box_row * 3 + box_col] = number
    

class Solver:
    def __init__(self):
        self.possibilities: dict[tuple[int, int], list[int]] = {}

    def check_number(self, grid: Grid, row: int, col: int, number: int) -> bool:
        if number in grid.get_row(row):
            return False
        
        if number in grid.get_column(col):
            return False
        
        # box_index = (row // 3) * 3 + (col // 3)
        if number in grid.get_box(self.box_index(row, col)):
            return False
        
        return True
    
    def get_valid_numbers(self, grid: Grid, row: int, col: int) -> list[int]:
        valid_numbers = []
        for number in range(1, 10):
            if self.check_number(grid, row, col, number):
                valid_numbers.append(number)
        return valid_numbers
    
    # Generate all of the possible valid numbers for each empty cell
    def initiate_possibilities(self, grid: Grid):
        for row in range(9):
            for col in range(9):
                if grid.grid[row][col] == 0:
                    valid_numbers = self.get_valid_numbers(grid, row, col)
                    self.possibilities[(row, col)] = valid_numbers
    
    # Returns True if no more empty cells remain
    def update_possibilities(self, grid: Grid):
        # Iterate through all empty cells (as this can only get smaller)
        for (row, col) in list(self.possibilities.keys()):
            # Remove filled cells from possibilities
            if grid.grid[row][col] != 0:
                del self.possibilities[(row, col)]

            # Update possibilities for remaining empty cells
            else:
                # Remove invalid numbers from existing possibilities
                current_possibilities = self.possibilities[(row, col)]
                self.possibilities[(row, col)] = [n for n in current_possibilities if self.check_number(grid, row, col, n)]

    

    # Searches the grid for cells that have only one valid number (no other number can go here)
    def scan_for_singles(self) -> bool:
        for (row, col), numbers in self.possibilities.items():
            if len(numbers) == 1:
                return True, (row, col, numbers[0])
            
        return False, (None, None, 0)
    
    # Searches each row for numbers that can only go in one position in that row
    def check_rows(self) -> bool:
        for row in range(9):
            # Dictionary to track viable positions for each number 1-9
            number_positions: dict[int, list[tuple[int, int]]] = {n: [] for n in range(1, 10)}

            # Check each cell in the row
            for col in range(9):
                # Check if the cell is empty and has possibilities
                if (row, col) in self.possibilities:
                    for number in self.possibilities[(row, col)]:
                        number_positions[number].append((row, col))

            for number, positions in number_positions.items():
                # Check if the number can only go in one position in the row
                if len(positions) == 1:
                    return True, (*positions[0], number)

        return False, (None, None, 0)
    
    def check_columns(self) -> bool:
        for col in range(9):
            # Dictionary to track viable positions for each number 1-9
            number_positions: dict[int, list[tuple[int, int]]] = {n: [] for n in range(1, 10)}

            # Check each cell in the column
            for row in range(9):
                # Check if the cell is empty and has possibilities
                if (row, col) in self.possibilities:
                    for number in self.possibilities[(row, col)]:
                        number_positions[number].append((row, col))

            for number, positions in number_positions.items():
                # Check if the number can only go in one position in the column
                if len(positions) == 1:
                    return True, (*positions[0], number
                                  )
            self.check_closed_sets(number_positions)

        return False, (None, None, 0)
    
    def check_boxes(self) -> bool:
        for box_index in range(9):
            # Dictionary to track viable positions for each number 1-9
            number_positions: dict[int, list[tuple[int, int]]] = {n: [] for n in range(1, 10)}

            box_row_start = (box_index // 3) * 3
            box_col_start = (box_index % 3) * 3

            # Check each cell in the box
            for r in range(box_row_start, box_row_start + 3):
                for c in range(box_col_start, box_col_start + 3):
                    # Check if the cell is empty and has possibilities
                    if (r, c) in self.possibilities:
                        for number in self.possibilities[(r, c)]:
                            number_positions[number].append((r, c))

            for number, positions in number_positions.items():
                # Check if the number can only go in one position in the box
                if len(positions) == 1:
                    r, c = positions[0]
                    return True, (r, c, number)
                
            self.check_closed_sets(number_positions)

            # Check for box-row and box-column interactions
            for number, positions in number_positions.items():                
                if len(positions) == 0:
                    continue

                if self.set_is_all_in_row(positions):
                    print(f"Found box-row interaction for number {number} in positions {positions}")
                    row_index = positions[0][0]

                    # Eliminate this number from other cells in the same row but outside this box
                    for c in range(9):
                        if (row_index, c) not in positions and (row_index, c) in self.possibilities:
                            if number in self.possibilities[(row_index, c)]:
                                self.possibilities[(row_index, c)].remove(number)

                if self.set_is_all_in_column(positions):
                    print(f"Found box-column interaction for number {number} in positions {positions}")
                    col_index = positions[0][1]

                    # Eliminate this number from other cells in the same column but outside this box
                    for r in range(9):
                        if (r, col_index) not in positions and (r, col_index) in self.possibilities:
                            if number in self.possibilities[(r, col_index)]:
                                self.possibilities[(r, col_index)].remove(number)

        return False, (None, None, 0)
    
    # Check for closed sets. E.g. if 1 & 7 can only go in two cells in a row/column/box, then no other numbers can go in those cells.
    # Also checks for subsets in a larger set.
    def check_closed_sets(self, number_positions: dict[int, list[tuple[int, int]]]) -> bool:
        number_of_empty_cells = sum(1 for positions in number_positions.values() if len(positions) > 0)

        # Find numbers that have the same possibilities
        for number in range(1, 10):
            # Check all other numbers
            current_viable_positions = number_positions[number]

            # Skip found numbers
            if len(current_viable_positions) <= 0:
                continue

            # Skip numbers where their number of positions is equal to the number of remaining cells
            if len(current_viable_positions) == number_of_empty_cells:
                continue

            matching_keys = [key for key, value in number_positions.items() if (len(value) > 0) and set(value).issubset(current_viable_positions)]

            # Expect the current number to be returned
            if len(matching_keys) == len(current_viable_positions):
                print(f"Found a closed set for numbers: {matching_keys} in positions: {current_viable_positions}")

                # Update the possibilities at these positions to only include these numbers
                for pos in current_viable_positions:
                    # Do not set to matching keys because this include the superset, and add false positives
                    # Instead, remove any that do not exist in matching keys
                    self.possibilities[pos] = [n for n in self.possibilities[pos] if n in matching_keys]
                
    def box_index(self, row: int, col: int) -> int:
        return (row // 3) * 3 + (col // 3)

    # Check if entirety of set exist within a box
    def set_is_all_in_box(self, positions_set: list[tuple[int,int]]) -> bool:
        # Get box index of each position
        box_indices = [self.box_index(r, c) for (r,c) in positions_set]
        # Check if all box indices are the same
        return all(box_index == box_indices[0] for box_index in box_indices)

    def set_is_all_in_row(self, positions_set: list[tuple[int,int]]) -> bool:
        row_indices = [r for (r,c) in positions_set]
        return all(row_index == row_indices[0] for row_index in row_indices)
    
    def set_is_all_in_column(self, positions_set: list[tuple[int,int]]) -> bool:
        col_indices = [c for (r,c) in positions_set]
        return all(col_index == col_indices[0] for col_index in col_indices)

    def solved(self) -> bool:
        return len(self.possibilities) == 0


if __name__ == "__main__":
    # No. 64. Only needed row checks to solve
    start_grid = [
        [0, 3, 9, 0, 6, 0, 0, 0, 0],
        [2, 0, 0, 1, 0, 0, 0, 0, 7],
        [0, 0, 4, 0, 5, 0, 3, 2, 0],
        [3, 0, 5, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 3, 0, 2, 0, 1, 0],
        [0, 8, 0, 0, 0, 0, 4, 0, 0],
        [4, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 2, 5, 1, 4, 0, 0, 0],
        [0, 5, 0, 0, 0, 0, 7, 0, 8]
    ]

    # No. 292 
    start_grid_2 = [
        [5, 0, 0, 0, 0, 0, 3, 0, 0],
        [0, 8, 1, 5, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 7, 0, 4, 0],
        [4, 0, 0, 0, 5, 8, 0, 0, 7],
        [0, 0, 0, 9, 4, 0, 0, 2, 0],
        [0, 0, 2, 0, 0, 1, 0, 0, 0],
        [0, 0, 0, 0, 1, 0, 0, 0, 0],
        [0, 5, 0, 0, 0, 0, 0, 3, 2],
        [0, 0, 3, 0, 7, 0, 0, 0, 6]
    ]

    # No.. 291
    start_grid_3 = [
        [6, 0, 0, 3, 0, 0, 7, 5, 0],
        [7, 0, 0, 0, 0, 8, 0, 0, 2],
        [1, 8, 0, 0, 2, 5, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 7],
        [3, 0, 0, 0, 0, 0, 6, 0, 0],
        [0, 0, 8, 0, 4, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 2, 0],
        [0, 0, 0, 6, 3, 0, 0, 0, 0],
        [8, 5, 9, 0, 0, 0, 0, 0, 0]
    ]

    grid = Grid(start_grid_3)
    grid.display()

    for i in range(9):
        print(f"Row {i+1}: {grid.get_row(i)}")
        print(f"Column {i+1}: {grid.get_column(i)}")
        print(f"Box {i+1}: {grid.get_box(i)}")
        print("")

    solver = Solver()
    solver.initiate_possibilities(grid)

    grid_updated = True
    while grid_updated:
        grid_updated = False

        single_found, (r, c, n) = solver.scan_for_singles()
        if single_found:
            print(f"Found single: {n} at ({r+1}, {c+1})")
            grid.update_grid(r, c, n)
            solver.update_possibilities(grid)
            grid.display()
            print("")
            grid_updated = True

        box_found, (r, c, n) = solver.check_boxes()
        if box_found:
            print(f"Found box-only: {n} at ({r+1}, {c+1})")
            grid.update_grid(r, c, n)
            solver.update_possibilities(grid)
            grid.display()
            print("")
            grid_updated = True

        row_found, (r, c, n) = solver.check_rows()
        if row_found:
            print(f"Found row-only: {n} at ({r+1}, {c+1})")
            grid.update_grid(r, c, n)
            solver.update_possibilities(grid)
            grid.display()
            print("")
            grid_updated = True

        col_found, (r, c, n) = solver.check_columns()
        if col_found:
            print(f"Found column-only: {n} at ({r+1}, {c+1})")
            grid.update_grid(r, c, n)
            solver.update_possibilities(grid)
            grid.display()
            print("")
            grid_updated = True


    if solver.solved():
        print("Sudoku solved!")    
    else:
        print("Could not solve the Sudoku.")