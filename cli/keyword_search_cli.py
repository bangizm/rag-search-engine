#!/usr/bin/env python3

import argparse
from search_utils import *


def main() -> None:
    parser = argparse.ArgumentParser(description="Keyword Search CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    search_parser = subparsers.add_parser("search", help="Search movies using BM25")
    search_parser.add_argument("query", type=str, help="Search query")

    args = parser.parse_args()

    match args.command:
        case "search":
            # print the search query here
            print(f'Searching for: {args.query}')
        case _:
            parser.print_help()

    movie_search(args.query)

if __name__ == "__main__":
    main()
