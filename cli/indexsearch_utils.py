import pickle
import os
from search_utils import *
import string
from nltk.stem import PorterStemmer
from collections import Counter, defaultdict
import math


class InvertedIndex():
    def __init__(self):
        self.index: defaultdict[str, set] = defaultdict(set)   #dict[str, set[int]] = {} # maps tokens (strings) <> sets of document IDs (integers)
        self.docmap = {} # maps document IDs to full document objects
        self.term_frequencies: defaultdict[int, Counter[str, int]] = defaultdict(Counter) # ID (int) <> Counter (obj)  
        self.doc_lengths: defaultdict[int, int] = defaultdict(int) # ID (int) <> document length in tokens (int)
        self.doc_lengths_path = os.path.join(CACHE_DIR, "doc_lengths.pkl")

    def __add_document(self, doc_id: int, text: str) -> None:
        for token in tokenize(text):
            self.index[token].add(doc_id)
            self.term_frequencies[doc_id][token] += 1
        self.doc_lengths[doc_id] = sum(self.term_frequencies[doc_id].values())

    def __get_avg_doc_length(self) -> float:
        num_docs = len(self.docmap)
        return sum(self.doc_lengths.values()) / num_docs if num_docs > 0 else 0.0
    
    def get_documents(self, term: str) -> list[int]:  # return sorted list of doc IDs for given token.  Assume input is single word/token.
        return sorted(list(self.index.get(term.lower(), [])))

    def get_tf(self, doc_id, term: str) -> int:
        tokens = tokenize(term)
        if len(tokens) != 1:
            raise Exception(f"Error: expected single token term in get_tf, got {term=}")
        return self.term_frequencies[doc_id][tokens[0]] if doc_id in self.term_frequencies else 0

    def get_idf(self, term):
        tokens = tokenize(term)
        if len(tokens) != 1:
            raise Exception(f"Error: expected single token term in get_id, got {term=}")
        print(f"get_idf: total_doc_count={len(self.docmap)}, term_match_doc_count={len(self.get_documents(tokens[0]))} for term '{tokens[0]}'")
        return math.log((len(self.docmap) + 1) / (len(self.get_documents(tokens[0])) + 1))

    def get_bm25_idf(self, term: str) -> float:
        tokens = tokenize(term)
        if len(tokens) != 1:
            raise Exception(f"Error: expected single token term in get_bm25_idf, got {term=}")
        N = len(self.docmap)
        df = len(self.get_documents(tokens[0]))
        return math.log((N - df + 0.5) / (df + 0.5) + 1)

    def get_bm25_tf(self, doc_id, term, k1=BM25_K1, b=BM25_B) -> float:
        tf = self.get_tf(doc_id, term)
        length_norm = 1 - b + b * (self.doc_lengths.get(doc_id, 0) / self.__get_avg_doc_length()) if self.__get_avg_doc_length() > 0 else 1
        return (tf * (k1 + 1)) / (tf + k1 * length_norm)

    def get_bm25(self, doc_id: int, term: str) -> float:
        return self.get_bm25_tf(doc_id, term) * self.get_bm25_idf(term)

    def bm25_search(self, query: str, limit: int) -> list:
        tokens = tokenize(query)
        scores: defaultdict[int, float] = defaultdict(float)
        doc_ids = set([doc_id for token in tokens for doc_id in self.get_documents(token)])
        for doc_id in doc_ids:
            scores[doc_id] = sum(self.get_bm25(doc_id, token) for token in tokens)
        results = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return [(score, self.docmap[doc_id]) for doc_id, score in results[:limit]]

    def build(self):
        # Add movie data to index using __add_document() by concatenating title and description.
        movies = load_movies()["movies"]
        for m in movies:
            self.__add_document(m["id"], f"{m['title']} {m['description']}")
            self.docmap[int(m["id"])] = m

    def save(self):
        os.makedirs(CACHE_DIR, exist_ok=True)
        with open(os.path.join(CACHE_DIR, "index.pkl"), 'wb') as f:
            pickle.dump(self.index, f, protocol=pickle.HIGHEST_PROTOCOL)
        with open(os.path.join(CACHE_DIR, "docmap.pkl"), 'wb') as f:
            pickle.dump(self.docmap, f, protocol=pickle.HIGHEST_PROTOCOL)
        with open(os.path.join(CACHE_DIR, "term_frequencies.pkl"), 'wb') as f:
            pickle.dump(self.term_frequencies, f, protocol=pickle.HIGHEST_PROTOCOL)
        with open(self.doc_lengths_path, 'wb') as f:
            pickle.dump(self.doc_lengths, f, protocol=pickle.HIGHEST_PROTOCOL)

    def load(self):
        with open(os.path.join(CACHE_DIR, "index.pkl"), 'rb') as f:
            self.index = pickle.load(f)
        with open(os.path.join(CACHE_DIR, "docmap.pkl"), 'rb') as f:
            self.docmap = pickle.load(f)
        with open(self.doc_lengths_path, 'rb') as f:
            self.doc_lengths = pickle.load(f)
        with open(os.path.join(CACHE_DIR, "term_frequencies.pkl"), 'rb') as f:
            self.term_frequencies = pickle.load(f)
        return self

def search_movies(query: str, print_limit=5):
    movie_index = InvertedIndex().load()
    tokens = tokenize(query)
    results = [item for token in tokens for item in movie_index.get_documents(token)]
    for idx, movie_id in enumerate(results):
        print(f'{idx+1}. {movie_index.docmap[movie_id]} {movie_id}')
        if idx >= print_limit:
            break

def bm25_search_command(query: str, limit=5):
    return InvertedIndex().load().bm25_search(query, limit)

def build_index():
    movie_index = InvertedIndex().build()
    movie_index.save()

def get_tf_command(doc_id: int, term: str) -> int: # TF = # times term appears in doc ID
    return InvertedIndex().load().get_tf(doc_id, term)

def get_idf_command(term: str) -> float:  # IDF = log(N / df) -> #docs_total / #docs_containing_term)
    return InvertedIndex().load().get_idf(term)

def get_tf_idf_command(doc_id: int, term: str) -> float:  # TF-IDF = TF * IDF
    return get_tf_command(doc_id, term) * get_idf_command(term)

def get_bm25_idf_command(term: str) -> float:
    return InvertedIndex().load().get_bm25_idf(term)

def bm25_tf_command(doc_id: int, term: str, k1: float = BM25_K1, b: float = BM25_B) -> float:
    return InvertedIndex().load().get_bm25_tf(doc_id, term, k1, b)
