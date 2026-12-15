"""Experimental text classifier; synthetic examples, not legal verification."""
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
import json
from pathlib import Path

def load_examples():
    return json.loads((Path(__file__).parent / 'data/classifier_examples.json').read_text())

def train():
    examples = load_examples()['train']
    model = make_pipeline(TfidfVectorizer(ngram_range=(1,2)), LogisticRegression(max_iter=1000, random_state=42))
    return model.fit([x[0] for x in examples], [x[1] for x in examples])

def evaluate(model):
    examples = load_examples()['test']
    return classification_report([x[1] for x in examples], model.predict([x[0] for x in examples]), zero_division=0, output_dict=True)

if __name__ == '__main__':
    print(json.dumps(evaluate(train()), indent=2))
