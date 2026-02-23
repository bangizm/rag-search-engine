import pickle
import os
from search_utils import *
import string
from nltk.stem import PorterStemmer

class InvertedIndex():
    def __init__(self):
        self.index: dict[str, set[int]] = {} # maps tokens (strings) <> sets of document IDs (integers)
        self.docmap = {} # maps document IDs to full document objects

    def __add_document(self, doc_id: int, text: str) -> None:
        # tokenize input text, then add each token to the index with the document ID.
        for token in tokenize(strclean(text).split()):
            if token not in self.index:
                self.index[token] = {int(doc_id),}
                #self.index[token] = set([int(doc_id)])
            else:
                self.index[token].add(int(doc_id))

    def get_documents(self, term: str) -> list[int]:
        # return set of document IDs for given token as a sorted ascending list.  Assume input is single word/token.
        return sorted(list(self.index.get(term.lower(), [])))

    def build(self):
        # iterate over all movies and add to (1) index (2) docmap
        # Add movie data to index using __add_document() by concatenating title and description.
        movies = load_movies()["movies"]
        for m in movies:
            self.__add_document(m["id"], f"{m['title']} {m['description']}")
            self.docmap[int(m["id"])] = m

    def save(self):
        # flush to disk using pickle module's dump fuction.
        # - 'cache/index.pkl' ## INDEX
        # - 'cache/docmap.pkl' ## docmap
        # create cache dir as needed
        abspath = os.path.abspath(".")
        cache_dir = os.path.join(abspath, "cache")
        if os.path.exists(cache_dir):
            if not os.path.isdir(cache_dir):
                raise Exception("Error: ./cache already exists, expecting a directory")
        else:
            os.makedirs(cache_dir)
            print("created ./cache directory")

        index_filepath = os.path.join(cache_dir, "index.pkl")
        with open(index_filepath, 'wb') as f:
            pickle.dump(self.index, f, protocol=pickle.HIGHEST_PROTOCOL)
    
        docmap_filepath = os.path.join(cache_dir, "docmap.pkl")
        with open(docmap_filepath, 'wb') as f:
            pickle.dump(self.docmap, f, protocol=pickle.HIGHEST_PROTOCOL)

