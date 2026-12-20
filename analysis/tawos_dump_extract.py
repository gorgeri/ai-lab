# Stream the TAWOS MySQL dump and keep, for the 23 projects we use, the Issue estimation fields and the
# title/description/story-point change history. No MySQL needed.
# Usage: python3 -I analysis/tawos_dump_extract.py data-raw/tawos-dump/TAWOS.sql.zip lore-generator/data/tawos-history.jsonl
import json, re, sys, zipfile, io, pathlib

src, out = sys.argv[1], sys.argv[2]
keys = {f.name.split("-")[0] for f in pathlib.Path("lore-generator/data/tawos").glob("*-train.csv")}
TOK = re.compile(r"'((?:[^'\\]|\\.)*)'|(NULL)|(-?[0-9][0-9.eE+-]*)|(\()|(\))")
UNESC = {"n": "\n", "r": "\r", "t": "\t", "0": "\0", "Z": "\x1a"}

def rows(line):
    row = None
    for m in TOK.finditer(line, line.index(" VALUES ") + 8):
        s, null, num, op, cl = m.groups()
        if op: row = []
        elif cl:
            if row is not None: yield row
            row = None
        elif row is not None:
            if s is not None: row.append(re.sub(r"\\(.)", lambda e: UNESC.get(e.group(1), e.group(1)), s))
            elif null: row.append(None)
            else: row.append(float(num) if any(c in num for c in ".eE") else int(num))

ISSUE = ["ID", "Jira_ID", "Issue_Key", "URL", "Title", "Description", "Description_Text", "Description_Code", "Type",
         "Priority", "Status", "Resolution", "Creation_Date", "Estimation_Date", "Resolution_Date", "Last_Updated",
         "Story_Point", "Timespent", "In_Progress_Minutes", "Total_Effort_Minutes", "Resolution_Time_Minutes",
         "Title_Changed_After_Estimation", "Description_Changed_After_Estimation", "Story_Point_Changed_After_Estimation"]
KEEP = ["Issue_Key", "Title", "Description_Text", "Creation_Date", "Estimation_Date", "Story_Point",
        "Title_Changed_After_Estimation", "Description_Changed_After_Estimation", "Story_Point_Changed_After_Estimation"]
ids, n_ch = {}, 0
with zipfile.ZipFile(src) as z, z.open("TAWOS.sql") as raw, open(out, "w") as fo:
    for line in io.TextIOWrapper(raw, encoding="utf-8", errors="replace"):
        if line.startswith("INSERT INTO `Issue` "):
            for r in rows(line):
                d = dict(zip(ISSUE, r))
                if (d["Issue_Key"] or "").split("-")[0] in keys:
                    ids[d["ID"]] = d["Issue_Key"]
                    fo.write(json.dumps({"kind": "issue", **{k: d[k] for k in KEEP}}, ensure_ascii=False) + "\n")
        elif line.startswith("INSERT INTO `Change_Log` "):  # issue ids mapped to keys later via the idmap row
            for r in rows(line):
                cid, field, fv, tv, fs, ts, ctype, date, author, iid = r[:10]
                if ctype in ("DESCRIPTION", "STORY_POINT"):
                    n_ch += 1
                    fo.write(json.dumps({"kind": "change", "issue_id": iid, "field": field, "from": fs, "to": ts,
                                         "type": ctype, "date": date, "id": cid}, ensure_ascii=False) + "\n")
    fo.write(json.dumps({"kind": "idmap", "map": ids}) + "\n")
print(f"issues {len(ids)}, changes kept {n_ch}")
