#!/usr/bin/env python3

import argparse
from search_utils import *
from indexsearch_utils import * 


def main() -> None:
    parser = argparse.ArgumentParser(description="Keyword Search CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    search_parser = subparsers.add_parser("search", help="Search movies using BM25")
    search_parser.add_argument("query", type=str, help="Search query")

    search_parser = subparsers.add_parser("build", help="Build movie inverted index and id docmap and save to disk")

    search_parser = subparsers.add_parser("tf", help="Return search word term frequency for given movie document id.")
    search_parser.add_argument("doc_id", type=int, help="Movie document id")
    search_parser.add_argument("term", type=str, help="Single word search term")

    args = parser.parse_args()
    movie_index = InvertedIndex()
    #print(f"__debug__ {args=}")

    match args.command:
        case "search":
            print(f'Searching for: {args.query}')
            search_movies(args.query)
        case "build":
            build_index()
            print("Successfully built and saved movie index to disk.")
        case "tf":
            result = get_term_frequency(args.doc_id, args.term)
            print(f"Search term '{args.term}' for movie id '{args.doc_id}' found {result} times.")
        case _:
            parser.print_help()


if __name__ == "__main__":
    main()
