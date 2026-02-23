#!/usr/bin/env python3

import argparse
from search_utils import *
from invertedindex import * 


def main() -> None:
    parser = argparse.ArgumentParser(description="Keyword Search CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    search_parser = subparsers.add_parser("search", help="Search movies using BM25")
    search_parser.add_argument("query", type=str, help="Search query")
    search_parser = subparsers.add_parser("build", help="Build movie inverted index and id docmap and save to disk")
    #search_parser.add_argument("build", type=str, help="Build movie index and docmap save to disk")

    args = parser.parse_args()
    print(f"__debug__ {args=}")

    match args.command:
        case "search":
            # print the search query here
            print(f'Searching for: {args.query}')
            movie_search(args.query)
        case "build":
            movie_index = InvertedIndex()
            movie_index.build()
            movie_index.save()
            docs = movie_index.get_documents('merida')
            # # print a message containing the first ID of the document for the oken 'merida' (Doc 'id' 4651 'title' "Brave")
            print(f"First document for token 'merida' = {docs[0]}")
        case _:
            parser.print_help()


if __name__ == "__main__":
    main()
