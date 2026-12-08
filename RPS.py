BEATS = {"R": "P", "P": "S", "S": "R"}  # BEATS[x] = move that beats x


def player(prev_play, state={}):
    # Empty prev_play means a new match: reset everything
    if prev_play == "":
        state.clear()
        state.update(opp=[], me=[], pairs={}, scores={}, preds={})
    opp, me = state["opp"], state["me"]
    if prev_play:
        opp.append(prev_play)

    # 1. Score each strategy: did it predict the opponent's last move?
    for name, guess in state["preds"].items():
        state["scores"][name] = state["scores"].get(name, 0) * 0.9 + (guess == prev_play)

    # 2. Each strategy predicts the opponent's next move
    preds = {}
    last = me[-1] if me else "R"

    # kris-style: counters my last move
    preds["counter_last"] = BEATS[last]

    # mrugesh-style: counters my most frequent move in the last 10
    window = me[-10:]
    preds["counter_freq"] = BEATS[max(set(window), key=window.count)] if window else "R"

    # abbey-style: predicts me from my move pairs
    if len(me) >= 2:
        key = me[-2] + me[-1]
        state["pairs"][key] = state["pairs"].get(key, 0) + 1
    options = {last + m: state["pairs"].get(last + m, 0) for m in "RPS"}
    preds["counter_pairs"] = BEATS[max(options, key=options.get)[-1]]

    # quincy-style: a repeating pattern, found by matching their last n moves
    for n in (3, 4, 5):
        if len(opp) > n:
            tail = opp[-n:]
            counts = {"R": 0, "P": 0, "S": 0}
            for i in range(len(opp) - n):
                if opp[i:i + n] == tail:
                    counts[opp[i + n]] += 1
            preds[f"pattern_{n}"] = max(counts, key=counts.get)

    state["preds"] = preds

    # 3. Follow the strategy that has been right most often lately
    best = max(preds, key=lambda k: state["scores"].get(k, 0))
    move = BEATS[preds[best]]
    me.append(move)
    return move