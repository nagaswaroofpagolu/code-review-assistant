"""Curated examples for a small offline similarity-based ML recommender.

This is retrieval, not generative AI or a proof of a defect. It is independent
of the deterministic AST findings. Examples are authored teaching snippets.
"""
from functools import lru_cache
import math
import re
from sklearn.feature_extraction.text import TfidfVectorizer

EXAMPLES = [
    ("Mutable default", "def add(item, cache=[]):\n    cache.append(item)\n    return cache", "A list default is reused across calls. Use None and create a fresh list inside."),
    ("Mutable default", "def save(key, store={}):\n    store[key] = 1\n    return store", "A dictionary default persists across calls. Initialize it inside the function."),
    ("Broad exception", "try:\n    value = int(text)\nexcept:\n    value = 0", "Catch the expected exception, such as ValueError; avoid silently swallowing other failures."),
    ("Broad exception", "try:\n    open(path)\nexcept Exception:\n    pass", "Handle expected I/O errors and surface unexpected exceptions."),
    ("Untrusted code execution", "def calculate(expression):\n    return eval(expression)", "Avoid eval for arbitrary user input. Use safe parsing or a restricted operator set."),
    ("Untrusted code execution", "def run(source):\n    exec(source)", "Do not execute untrusted text. Use a fixed set of supported operations."),
    ("Resource handling", "file = open(filename)\ncontents = file.read()\nreturn contents", "Use a context manager with open(...) so resources close, including on exceptions."),
    ("Resource handling", "handle = open(path, 'w')\nhandle.write(data)", "Use 'with open(...) as handle:' to guarantee closure."),
    ("Unsafe SQL construction", "cursor.execute(f'SELECT * FROM users WHERE name = {name}')", "Use parameterized queries and pass values separately from SQL."),
    ("Unsafe SQL construction", "db.execute('SELECT * FROM users WHERE id = ' + user_id)", "Bind user input using placeholders rather than string concatenation."),
    ("Hard-coded credential", "password = 'secret123'\nconnect(username,password)", "Avoid embedding actual credentials; load configuration securely."),
    ("Hard-coded credential", "api_key = 'abc123'\nsend(api_key)", "Read API credentials from an environment variable and keep them out of version control."),
    ("Comparison with None", "if item == None:\n    return False", "Use identity comparison: item is None."),
    ("Comparison with None", "if data != None:\n    process(data)", "Use 'is not None' rather than equality comparison."),
    ("Potential off-by-one indexing", "for i in range(len(items)+1):\n    print(items[i])", "The final index equals len(items), which is outside the list."),
    ("Potential off-by-one indexing", "for index in range(0,len(values)+1):\n    total += values[index]", "Iterate over the values directly or use range(len(values))."),
    ("Division by zero", "def mean(values):\n    return sum(values)/len(values)", "Specify how empty collections are handled before dividing."),
    ("Division by zero", "def divide(a,b):\n    return a/b", "Validate the denominator if zero is invalid for the function's contract."),
    ("Repeated linear lookup", "for item in records:\n    if item in other_list:\n        matches.append(item)", "Convert the second collection to a set when membership tests dominate and elements are hashable."),
    ("Repeated linear lookup", "for user in users:\n    if user in banned_ids:\n        continue", "If banned_ids is a long list, use a set for repeated membership checks."),
    ("Mutable input side effect", "def ordered(data):\n    data.sort()\n    return data", "Clarify mutation in the contract; use sorted(data) for a new list."),
    ("Mutable input side effect", "def append_value(values, value):\n    values.append(value)\n    return values", "Mutating an argument can surprise callers; document it or return a new list."),
    ("Recursive base case", "def factorial(n):\n    return n * factorial(n-1)", "Recursive functions need a base case and bounds validation."),
    ("Recursive base case", "def countdown(n):\n    return countdown(n-1)", "Stop recursion when a defined condition is reached."),
    ("Boolean return simplification", "if condition:\n    return True\nelse:\n    return False", "If condition is a bool, return it directly; otherwise consider bool(condition)."),
    ("Boolean return simplification", "if x > 0:\n    return True\nreturn False", "Return the comparison expression directly when readability improves."),
]

def normalize(source):
    # Keep syntax tokens and identifiers. Replace string literals and numbers by
    # placeholders; retrieval relies on lexical/character similarity, not execution.
    source=re.sub(r"(['\"]).*?\1"," STR ",source)
    source=re.sub(r"\b\d+(?:\.\d+)?\b"," NUM ",source)
    return source.lower()[:30000]

@lru_cache(maxsize=1)
def model():
    # char n-gram TF-IDF works even with changed identifier names.
    vectorizer=TfidfVectorizer(analyzer="char",ngram_range=(3,5),sublinear_tf=True)
    vectors=vectorizer.fit_transform([normalize(e[1]) for e in EXAMPLES])
    return vectorizer,vectors

def retrieve(source):
    vectorizer,vectors=model()
    # Query short windows as well as full code; do not hide matches in large files.
    lines=source.splitlines()
    blocks=[("Full source",source)]+[(f"Lines {i+1}–{min(i+5,len(lines))}","\n".join(lines[i:i+5])) for i in range(0,min(len(lines),400),3)]
    queries=vectorizer.transform([normalize(s) for _,s in blocks])
    scores=(queries @ vectors.T).toarray()
    matches={}
    for eidx,example in enumerate(EXAMPLES):
        index=int(scores[:,eidx].argmax()); score=float(scores[index,eidx])
        if score<0.12: continue
        label,code,tip=example
        if label not in matches or score>matches[label]["similarity"]:
            matches[label]={"category":label,"similarity":round(score,3),"example":code,"advice":tip,"source_region":blocks[index][0]}
    return sorted(matches.values(),key=lambda x:-x["similarity"])[:4]
