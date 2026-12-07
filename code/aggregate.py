import json, glob, os, collections

NAMES = {"AL":"Alabama","AK":"Alaska","AZ":"Arizona","AR":"Arkansas","CA":"California","CO":"Colorado",
"CT":"Connecticut","DE":"Delaware","DC":"District of Columbia","FL":"Florida","GA":"Georgia","HI":"Hawaii",
"ID":"Idaho","IL":"Illinois","IN":"Indiana","IA":"Iowa","KS":"Kansas","KY":"Kentucky","LA":"Louisiana",
"ME":"Maine","MD":"Maryland","MA":"Massachusetts","MI":"Michigan","MN":"Minnesota","MS":"Mississippi",
"MO":"Missouri","MT":"Montana","NE":"Nebraska","NV":"Nevada","NH":"New Hampshire","NJ":"New Jersey",
"NM":"New Mexico","NY":"New York","NC":"North Carolina","ND":"North Dakota","OH":"Ohio","OK":"Oklahoma",
"OR":"Oregon","PA":"Pennsylvania","RI":"Rhode Island","SC":"South Carolina","SD":"South Dakota",
"TN":"Tennessee","TX":"Texas","UT":"Utah","VT":"Vermont","VA":"Virginia","WA":"Washington",
"WV":"West Virginia","WI":"Wisconsin","WY":"Wyoming"}

games_by_state = collections.defaultdict(collections.Counter)   # player -> {state: games seen}
chars_all = {}                                                  # player -> Counter of characters

for path in glob.glob("data/*.json"):
    st = os.path.basename(path)[:-5]
    for pid, rec in json.load(open(path)).items():
        games_by_state[pid][st] += sum(rec["chars"].values())
        chars_all.setdefault(pid, collections.Counter()).update(rec["chars"])

state_mains = collections.defaultdict(collections.Counter)      # state -> {main character: players}
dropped = 0
for pid, by_state in games_by_state.items():
    home, g = by_state.most_common(1)[0]
    if g / sum(by_state.values()) < 0.6:    # no clear home state, skip
        dropped += 1
        continue
    main = chars_all[pid].most_common(1)[0][0]
    state_mains[home][main] += 1             # one vote per player

out = {}
for st, counter in state_mains.items():
    if st not in NAMES: continue
    n = sum(counter.values())
    top, c = counter.most_common(1)[0]
    out[NAMES[st]] = {"top": top, "share": c / n, "n": n,
                      "counts": dict(counter.most_common(5))}

json.dump(out, open("states.json", "w"), indent=1)
print("states with data:", len(out), "| players dropped (no clear home state):", dropped)