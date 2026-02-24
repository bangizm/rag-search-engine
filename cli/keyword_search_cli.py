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

    search_parser = subparsers.add_parser("idf", help="Return inverse document frequency for given search term.")
    search_parser.add_argument("term", type=str, help="Single word search term")

    search_parser = subparsers.add_parser("tfidf", help="Return term frequency inverse document frequency score for given movie document id and search term.")
    search_parser.add_argument("doc_id", type=int, help="Movie document id")
    search_parser.add_argument("term", type=str, help="Single word search term")

    search_parser = subparsers.add_parser("bm25idf", help="Return BM25 inverse document frequency score for given search term.")
    search_parser.add_argument("term", type=str, help="Single word search term")

    bm25_tf_parser = subparsers.add_parser("bm25tf", help="Return BM25 term frequency score for a given document ID, term, and optional K1 parameter.")
    bm25_tf_parser.add_argument("doc_id", type=int, help="Movie document id")
    bm25_tf_parser.add_argument("term", type=str, help="Single word term to get BM25 TF score for")
    bm25_tf_parser.add_argument("k1", type=float, nargs='?', default=BM25_K1, help="Tunable BM25 K1 parameter")
    bm25_tf_parser.add_argument("b", type=float, nargs='?', default=BM25_B, help="Tunable BM25 B parameter")

    bm25search_parser = subparsers.add_parser("bm25search", help="Search movies using full BM25 scoring")
    bm25search_parser.add_argument("query", type=str, help="Search query")
    bm25search_parser.add_argument("limit", type=int, nargs='?', default=5, help="Limit number of results(default 5)")

    args = parser.parse_args()
    #print(f"__debug__ {args=}")

    match args.command:
        case "search":
            print(f'Searching for: {args.query}')
            search_movies(args.query)
        case "build":
            build_index()
            print("Successfully built and saved movie index to disk.")
        case "tf":
            result = get_tf_command(args.doc_id, args.term)
            print(f"Search term '{args.term}' for movie id '{args.doc_id}' found {result} times.")
        case "idf":
            result = get_idf_command(args.term)
            print(f"Inverse document frequency of '{args.term}': {result:.2f}")
        case "tfidf":
            result = get_tf_idf_command(args.doc_id, args.term)
            print(f"TF-IDF score of '{args.term}' in document '{args.doc_id}': {result:.2f}")
        case "bm25idf":
            result = get_bm25_idf_command(args.term)
            print(f"BM25 IDF score of '{args.term}': {result:.2f}")
        case "bm25tf":
            result = bm25_tf_command(args.doc_id, args.term, args.k1, args.b)
            print(f"BM25 TF score of '{args.term}' in document '{args.doc_id}': {result:.2f}")
        case "bm25search":
            results = bm25_search_command(args.query, args.limit)
            print(f"BM25 search results for query '{args.query}' (limit {args.limit}):")
            for idx, result in enumerate(results):
                print(f'{idx+1}. ({result[1]["id"]}) {result[1]["title"]} - Score: {result[0]:.2f}')
        case _:
            parser.print_help()


if __name__ == "__main__":
    main()
