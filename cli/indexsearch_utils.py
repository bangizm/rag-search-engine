import pickle
import os
from search_utils import *
import string
from nltk.stem import PorterStemmer
from collections import Counter, defaultdict

class InvertedIndex():
    def __init__(self):
        self.index: defaultdict[str, set] = defaultdict(set)   #dict[str, set[int]] = {} # maps tokens (strings) <> sets of document IDs (integers)
        self.docmap = {} # maps document IDs to full document objects
        self.term_frequencies: defaultdict[int, Counter[str, int]] = defaultdict(Counter) # ID (int) <> Counter (obj)  

    def __add_document(self, doc_id: int, text: str) -> None:
        # tokenize input text, then add each token to the index with the document ID.
        for token in tokenize(text):
            #token = PorterStemmer().stem(token)
            self.index[token].add(doc_id)
            self.term_frequencies[doc_id][token] += 1

    def __add_document_old(self, doc_id: int, text: str) -> None:
        # tokenize input text, then add each token to the index with the document ID.
        for token in tokenize(text):
            token = PorterStemmer().stem(token)
            if token not in self.index:
                self.index[token] = {int(doc_id),}
            else:
                self.index[token].add(int(doc_id))
            if doc_id == 424:
                print(f"__debug__ adding token '{token}' for doc_id {doc_id} to term_frequencies") 
            if doc_id not in self.term_frequencies:
                self.term_frequencies[doc_id] = Counter(token=1)
            else:
                self.term_frequencies[doc_id][token] += 1

    def get_documents(self, term: str) -> list[int]:
        # return set of document IDs for given token as a sorted ascending list.  Assume input is single word/token.
        return sorted(list(self.index.get(term.lower(), [])))

    def get_tf(self, doc_id, term: str) -> int:
        #print(f"get_tf: doc_id={doc_id} type:({type(doc_id)}), term={term} size of term_frequencies={len(self.term_frequencies)}")
        tokens = tokenize(term)
        #print(f"get_tf: tokens={tokens}")
        if len(tokens) != 1:
            raise Exception("Error: expected single token term in get_tf, got {term=}")
        if doc_id not in self.term_frequencies:
            return 0
        #print(f"get_tf: term_frequencies for doc_id {doc_id} = {self.term_frequencies[doc_id]}")
        return self.term_frequencies[doc_id][tokens[0]]

    def build(self):
        # Add movie data to index using __add_document() by concatenating title and description.
        movies = load_movies()["movies"]
        for m in movies:
            self.__add_document(m["id"], f"{m['title']} {m['description']}")
            self.docmap[int(m["id"])] = m

    def save(self):
        abspath = os.path.abspath(".")
        cache_dir = os.path.join(abspath, "cache")
        if os.path.exists(cache_dir):
            if not os.path.isdir(cache_dir):
                raise Exception("Error: ./cache already exists, expecting a directory")
        else:
            os.makedirs(cache_dir)
            print("created ./cache directory")

        with open(os.path.join(cache_dir, "index.pkl"), 'wb') as f:
            pickle.dump(self.index, f, protocol=pickle.HIGHEST_PROTOCOL)
        with open(os.path.join(cache_dir, "docmap.pkl"), 'wb') as f:
            pickle.dump(self.docmap, f, protocol=pickle.HIGHEST_PROTOCOL)
        with open(os.path.join(cache_dir, "term_frequencies.pkl"), 'wb') as f:
            pickle.dump(self.term_frequencies, f, protocol=pickle.HIGHEST_PROTOCOL)

    def load(self):
        abspath = os.path.abspath(".")
        cache_dir = os.path.join(abspath, "cache")
        
        with open(os.path.join(cache_dir, "index.pkl"), 'rb') as f:
            self.index = pickle.load(f)
        with open(os.path.join(cache_dir, "docmap.pkl"), 'rb') as f:
            self.docmap = pickle.load(f)
        with open(os.path.join(cache_dir, "term_frequencies.pkl"), 'rb') as f:
            self.term_frequencies = pickle.load(f)

def search_movies(query: str):
    # load index and docmap from disk, then search for query string and print results.
    movie_index = InvertedIndex()
    movie_index.load()
    #movie_search(query, movie_index)
    tokens = tokenize(query)
    results = []
    for token in tokens:
        results.extend(movie_index.get_documents(token))
    for idx, movie_id in enumerate(results):
        print(f'{idx+1}. {movie_index.docmap[movie_id]} {movie_id}')
        if idx >= 5:
            break

def build_index():
    movie_index = InvertedIndex()
    movie_index.build()
    movie_index.save()

def get_term_frequency(doc_id, term):
    movie_index = InvertedIndex()
    movie_index.load()
    return movie_index.get_tf(doc_id, term)