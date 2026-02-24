#!/usr/bin/env python3

import os
import argparse
import json
import string
from nltk.stem import PorterStemmer

MAX_RESULTS = 40
PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
MOVIE_FILEPATH = os.path.join(PROJECT_ROOT, "data", "movies.json")
STOPWORDS_FILEPATH = os.path.join(PROJECT_ROOT, "data", "stopwords.txt")
CACHE_DIR = os.path.join(PROJECT_ROOT, "cache")

BM25_K1 = 1.5
BM25_B = 0.75

def load_movies():
    try:
        with open(MOVIE_FILEPATH, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: File {MOVIE_FILEPATH} not found.")
        return {"movies": []}

def strclean_old(s:str) -> str:
    stemmer = PorterStemmer()
    return stemmer.stem(s.translate(str.maketrans("", "", string.punctuation)).lower())

def tokenize_wordlist(words: list[str]) -> list[str]:
    try:
        with open(STOPWORDS_FILEPATH, 'r') as f:
            stopwords = set(f.read().splitlines())
            tokens = [token for token in words if token not in stopwords]
            return tokens
    except FileNotFoundError:
        print(f"Error: File {STOPWORDS_FILEPATH} not found.")
        return []   

def strclean(s: str) -> list[str]:
    stemmer = PorterStemmer()
    tokens = [token.lower() for token in s.split()]
    return [stemmer.stem(token.translate(str.maketrans("", "", string.punctuation))) for token in tokens]

def tokenize(words: str) -> list[str]:
    stemmer = PorterStemmer()
    tokens = tokenize_wordlist(words.lower().translate(str.maketrans("", "", string.punctuation)).split())
    return [stemmer.stem(token) for token in tokens]
    
    #1. Lowercase and remove punctuation from the entire string.
    #2. Split into individual tokens.
    #3. Remove stopwords.
    #4. Apply stemming to the remaining tokens.
    #tokens = [strclean(word) for word in words.split() if strclean(word) != '']
    #return tokenize_wordlist(tokens)
    #return [strclean(word) for word in words.split() if strclean(word) != '']

def str_match(s1, s2):
    #### LOWER CHECK!  ALSO MAX REULTS CHECK.  ALSO EMPTY TOKENS CHECK
    s1_clean = strclean_old(s1.lower()).split()
    s2_clean = strclean_old(s2.lower()).split()
    s1_clean = tokenize_wordlist(s1_clean)
    s2_clean = tokenize_wordlist(s2_clean)
    return any(word in s2_words for word in s1_clean for s2_words in s2_clean)
    #return any(word in s2_clean for word in s1_clean)

def str_match2(s1, s2):
    #### LOWER CHECK!  ALSO MAX REULTS CHECK.  ALSO EMPTY TOKENS CHECK
    s1_clean = strclean_old(s1.lower()).split()
    s2_clean = strclean_old(s2.lower())#.split()
    return any(word in s2_clean for word in s1_clean)

def movie_search(query, inverted_index):
    tokens = tokenize_wordlist(strclean_old(query).split())
    print(f"DEBUG: Tokens after cleaning and stopword removal: {tokens=}")
    results = []
    for token in tokens:
        results.extend(inverted_index.get_documents(token))
        #print(f"DEBUG: Results for token '{token=}': num results {inverted_index.get_documents(token)}")
    #print(f"___DEBUG: Results for tokens '{tokens=}': num results {len(results)} {results=}")
    for idx, movie_id in enumerate(results):
        print(f'{idx+1}. {inverted_index.docmap[movie_id]} {movie_id}')
    
def movie_search_from_file(query):
    movie_db = load_movies()
    results = []
    for movie in movie_db["movies"]:
        if str_match(query, movie["title"]):
            results.append(movie)
    for i in range(min([len(results), MAX_RESULTS])):
        print(f"{i+1}. {results[i]['title']} {results[i]['id']}")
    
