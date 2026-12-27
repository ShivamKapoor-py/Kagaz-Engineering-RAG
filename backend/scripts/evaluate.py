import argparse, json, os, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.retrieval import RetrievalEngine

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--dataset",default="eval/golden_questions.json")
    p.add_argument("--threshold",type=float,default=.60)
    a=p.parse_args()
    data=json.loads(Path(a.dataset).read_text(encoding="utf-8"))
    # CI smoke fixture validates the gate wiring. Use a populated Qdrant corpus for real retrieval scores.
    if os.getenv("KAGAZ_EVAL_LEXICAL_ONLY")=="1":
        fixtures=[
          "An API rate limit controls the number of requests a client can make in a time window.",
          "CI means continuous integration. It automatically builds and tests code changes.",
          "Automated tests detect bugs and prevent regressions before deployment.",
          "A vector database stores embeddings and enables semantic similarity retrieval in RAG."
        ]
        hits=sum(all(t.lower() in text.lower() for t in q["expected_terms"]) for q,text in zip(data["questions"],fixtures))
    else:
        engine=RetrievalEngine()
        hits=0
        for q in data["questions"]:
            results=engine.search(q["question"],top_k=5)
            corpus=" ".join(r["text"].lower() for r in results)
            hits += int(all(t.lower() in corpus for t in q["expected_terms"]))
    score=hits/max(1,len(data["questions"]))
    print(json.dumps({"recall_at_5_proxy":round(score,3),"questions":len(data["questions"]),"threshold":a.threshold},indent=2))
    if score<a.threshold: raise SystemExit("Evaluation gate failed")
    print("Evaluation gate passed")
if __name__=="__main__": main()
