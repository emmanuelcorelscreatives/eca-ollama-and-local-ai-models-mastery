import json
index = json.load(open("index.json"))
chunk = index["chunks"][1]
print("Embedding model:", index["embed_model"])
print("Indexed chunks:", len(index["chunks"]))
print("Sample chunk:", chunk["source"], "| part", chunk["part"])
print("Embedding dimensions:", len(chunk["embedding"]))
print("First 6 values:", chunk["embedding"][:6])
