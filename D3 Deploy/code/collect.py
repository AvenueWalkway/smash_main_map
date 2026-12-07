import os, time, json, collections, requests

TOKEN = os.environ["STARTGG_TOKEN"]
URL = "https://api.start.gg/gql/alpha"
GAME = 1386            # Smash Ultimate
AFTER = 1730000000     # unix time; only tournaments after this (about Nov 2024, adjust)
MAX_PAGES = 2          # tournament pages per state (25 each), keeps runtime sane
STATES = ["PA","CA","TX","FL","NY","GA","NJ","IL","OH","WA","NC","VA","MI","MA","MD","AZ","CO","TN","IN","MO",
          "MN","WI","OR","SC","KY","LA","AL","OK","CT","UT","NV","IA","KS","AR","NE","MS","NM","ID","NH","HI",
          "ME","WV","MT","RI","DE","SD","ND","AK","VT","WY","DC"]

os.makedirs("data", exist_ok=True)

def gql(query, variables):
    for _ in range(6):
        r = requests.post(URL, json={"query": query, "variables": variables},
                  headers={"Authorization": f"Bearer {TOKEN}"}, timeout=30)
        if r.status_code == 429:
            time.sleep(20); continue
        if r.status_code != 200:
            print("HTTP", r.status_code, r.text[:200]); time.sleep(5); continue
        body = r.json()
        if "errors" in body:
            print("GraphQL error:", body["errors"][0].get("message")); return None
        time.sleep(0.8)   # stay under the rate limit
        return body["data"]
    return None

T_Q = """query($state:String,$page:Int){tournaments(query:{perPage:25,page:$page,
 filter:{addrState:$state,videogameIds:[%d],afterDate:%d}}){
 pageInfo{totalPages} nodes{name events(filter:{videogameId:[%d]}){id}}}}""" % (GAME, AFTER, GAME)

S_Q = """query($id:ID,$page:Int){event(id:$id){sets(perPage:6,page:$page){
 pageInfo{totalPages} nodes{games{selections{
 entrant{participants{player{id gamerTag}}} character{name}}}}}}}"""

for state in STATES:
    out = f"data/{state}.json"
    if os.path.exists(out):
        print("skip", state); continue
    players = {}   # id -> {"tag": str, "chars": Counter}
    for page in range(1, MAX_PAGES + 1):
        d = gql(T_Q, {"state": state, "page": page})
        if not d: break
        t = d["tournaments"]
        for tour in t["nodes"]:
            for ev in tour["events"]:
                print("  ", state, tour["name"], "event", ev["id"], "| players:", len(players), flush=True)
                for sp in range(1, 7):   # up to 6 pages of 6 sets per event
                    e = gql(S_Q, {"id": ev["id"], "page": sp})
                    if not e or not e["event"]: break
                    sets = e["event"]["sets"]
                    for st in sets["nodes"]:
                        for g in st["games"] or []:
                            for sel in g["selections"] or []:
                                if not sel.get("character"): continue
                                try:
                                    p = sel["entrant"]["participants"][0]["player"]
                                except (TypeError, IndexError, KeyError):
                                    continue
                                rec = players.setdefault(str(p["id"]),
                                      {"tag": p["gamerTag"], "chars": collections.Counter()})
                                rec["chars"][sel["character"]["name"]] += 1
                    if sp >= sets["pageInfo"]["totalPages"]: break
        print(state, "page", page, "players so far:", len(players))
        if page >= t["pageInfo"]["totalPages"]: break
    json.dump({k: {"tag": v["tag"], "chars": dict(v["chars"])} for k, v in players.items()},
              open(out, "w"))
    print("saved", out)