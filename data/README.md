# Dataset

The project's CSV dataset is included in this folder.

## Dataset files

- `authors.csv`
- `categories.csv`
- `books.csv`
- `book_copies.csv`
- `members.csv`
- `loans.csv`
- `fines.csv`

## Import order

Load the CSV files in this order because of foreign-key dependencies:

1. authors
2. categories
3. books
4. book_copies
5. members
6. loans
7. fines

`return_date` in `loans.csv` and `paid_date` in `fines.csv` may be empty. These values represent SQL `NULL`.

The main project import instructions are in `data_insertion.sql`.
