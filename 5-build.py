import json, re
seed=[json.loads(l) for l in open('seed_malayalam.jsonl',encoding='utf-8') if l.strip()]
imp=[json.loads(l) for l in open('improved_raw.jsonl',encoding='utf-8') if l.strip()]
assert len(seed)==len(imp), (len(seed),len(imp))

# original dataset (as submitted to Adaption)
with open('original_seed.jsonl','w',encoding='utf-8') as fh:
    for r in seed:
        fh.write(json.dumps({k:r[k] for k in ('id','category','instruction','response')}, ensure_ascii=False)+"\n")

# improved dataset (adapted rows, category carried from the source row)
with open('improved_adapted.jsonl','w',encoding='utf-8') as fh:
    for s,r in zip(seed,imp):
        fh.write(json.dumps({"id":s["id"],"category":s["category"],
            "instruction":r["enhanced_prompt"].strip(),
            "response":r["enhanced_completion"].strip()}, ensure_ascii=False)+"\n")

# side-by-side pairs for the demo page
pairs=[]
for i,(s,r) in enumerate(zip(seed,imp),1):
    pairs.append({"idx":i,"id":s["id"],"category":s["category"],
        "original_prompt":s["instruction"],"original_response":s["response"],
        "improved_prompt":r["enhanced_prompt"].strip(),"improved_response":r["enhanced_completion"].strip()})
json.dump(pairs, open('pairs.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('built', len(seed), 'rows')
