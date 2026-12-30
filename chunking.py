import json
from pathlib import Path
tokens=(" ".join(f"word{i}" for i in range(1,101))).split()
windows=[]
for start in range(0,len(tokens),30):
    part=tokens[start:start+40]
    windows.append({"start_offset":start,"word_count":len(part),"text":" ".join(part)})
    if start+40>=len(tokens): break
print(json.dumps(windows,indent=2))
