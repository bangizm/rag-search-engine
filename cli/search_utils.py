#!/usr/bin/env python3

import os
import argparse
import json
import string
MAX_RESULTS = 20
PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
MOVIE_FILEPATH = os.path.join(PROJECT_ROOT, "data", "movies.json")


def load_movies():
    try:
        with open(MOVIE_FILEPATH, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: File {MOVIE_FILEPATH} not found.")
        return {"movies": []}

def strclean(s):
    return s.translate(str.maketrans("", "", string.punctuation)).lower()

def str_match(s1, s2):
    #### LOWER CHECK!  ALSO MAX REULTS CHECK.  ALSO EMPTY TOKENS CHECK
    s1_clean = strclean(s1.lower()).split()
    s2_clean = strclean(s2.lower()).split()
    if s2 == "Faster, Pussycat! Kill! Kill!":
        print(f"DEBUG: s1_clean: {s1_clean}, s2_clean: {s2_clean}")
    return any(word in s2_words for word in s1_clean for s2_words in s2_clean)
    #return any(word in s2_clean for word in s1_clean)

def str_match2(s1, s2):
    #### LOWER CHECK!  ALSO MAX REULTS CHECK.  ALSO EMPTY TOKENS CHECK
    s1_clean = strclean(s1.lower()).split()
    s2_clean = strclean(s2.lower())#.split()
    if s2 == "Faster, Pussycat! Kill! Kill!":
        print(f"DEBUG: s1_clean: {s1_clean}, s2_clean: {s2_clean}")
    return any(word in s2_clean for word in s1_clean)

def movie_search(query):
    movie_db = load_movies()
    results = []
    for movie in movie_db["movies"]:
        if str_match(query, movie["title"]):
            results.append(movie)
    for i in range(min([len(results), MAX_RESULTS])):
        print(f"{i+1}. {results[i]['title']} {results[i]['id']}")
    
