#!/usr/bin/env python3
"""How each game's page finds a finished game, and gets its report: a report.json beside the
browser player, with the button's two scripts.

    python3 button/games.py [GAME ...]         (after the game is built; no GAME: all of them)

The addresses move whenever a cartridge changes, so run it, or `make button`,
again when a new cartridge goes on a page. It stops if the cartridge that was
built is not the one on the page. report.js says what each part is.
"""
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.dirname(os.path.dirname(HERE))

# game: its symbols (and the cartridge beside them), the cartridge on the page, and where report.json goes
WHERE = {
    "lot-and-block": ("grow-test/build/growtown", "site/lot-and-block.bin", "site/player"),
    "many-worlds": ("build/many-worlds", "downloads/many-worlds.bin", "play"),
    "phosphor-deep": ("build/phosphor-deep", "downloads/phosphor-deep-prototype-11.bin", "play"),
    "please-go-on": ("build/please-go-on", "downloads/please-go-on.bin", "play"),
    "county-seat": ("game/build/countyseat", "site/county-seat.bin", "site/player"),
    "stake-and-claim": ("game-colour/build/stakecolour", "site/stake-and-claim.bin", "site/player"),
    "wake-diver": ("build/wake-diver", "site/wake-diver.bin", "site/player"),
    "last-lamp-down": ("build/last-lamp-down", "site/last-lamp-down.bin", "site/player"),
}
# the repo's folder, where it is not the game's name
FOLDER = {"last-lamp-down": "lamp-down"}


def spec(game, S):
    """S: the cartridge's symbols."""
    is_ = lambda name, least, most=None: [S[name], least, least if most is None else most]
    page = lambda: (S["MSG_PAGE"] - 0xF0) * 256
    if game == "lot-and-block":
        # The final grade, a town that went bankrupt, or the charts. The
        # second console is put on the report card at once, and left of that is the code.
        block, code = is_("room", S["ROOM_BLOCK"]), is_("room", S["ROOM_CODE"])
        return dict(over=[[block, is_("CARD", S["FIN_FIRST"], 255)]], keys=[dict(when=[block, is_("CARD", 1, 255)], press="left")],
                    done=[code, is_("QST", S["QS_FIX"], S["QS_DONE"])], message=[S["RAM_MSG"], S["STATS"] & 0x3FF],
                    poke={S["CARD"]: 1, S["DX"]: 0, S["DY"]: 0},
                    making="Your town's report is being made...", ready="Your town's report is ready. It opens in a new tab, and you can keep it there.")
    if game == "many-worlds":
        over = [is_("room", 0), is_("state", S["ST_END"])]
        return dict(over=[over], keys=[dict(when=over, press="right")], done=[is_("room", S["ROOM_QR"]), is_("qstep", S["QS_CODE"], S["QS_DONE"])],
                    letters=dict(at=S["qv"], first="B"), making="Your tale is over. Its report is being made...")
    if game == "phosphor-deep":
        over = [is_("room", S["ROOM_DEEP"]), is_("RST", 2, 3)]
        return dict(over=[over], keys=[dict(when=over, press="right")], done=[is_("room", S["ROOM_CODE"]), is_("QST", S["QS_FIX"], S["QS_DONE"])],
                    message=[S["RAM_LOG"], page()], making="The adventure is over. Its report is being made...")
    if game == "please-go-on":
        case, note = [is_("room", 0), is_("scr", S["S_ENDWAIT"], S["S_END"])], [is_("room", 0), is_("scr", S["S_NOTE"])]
        return dict(over=[case, note], keys=[dict(when=note, press="right"), dict(when=case, press="fire")],
                    done=[is_("room", S["ROOM_CODE"]), is_("QST", S["QS_FIX"], S["QS_DONE"])], message=[S["RAM_QR"], page()],
                    making="The case is closed. Its report is being made...")
    if game == "county-seat":
        play = is_("room", S["ROOM_PLAY"])
        won, menu = [play, is_("GS", 3, 5)], [play, is_("GS", 7)]
        return dict(over=[won, menu], keys=[dict(when=won, press="fire"), dict(when=menu + [is_("MROW", 7)], press="fire"), dict(when=menu, press="down")],
                    done=[is_("room", S["ROOM_CODE"]), is_("QST", S["QS_FIX"], S["QS_DONE"])], message=[S["RAM_QR"], page()])
    if game == "stake-and-claim":
        won, menu = [is_("room", S["ROOM_BOARD"]), is_("MODE", 3)], [is_("room", S["ROOM_TITLE"]), [S["Q"] + 3, 4, 4]]      # (Q+3: which page of the title's screen; 4 is the menu after a game)
        return dict(over=[won, menu], keys=[dict(when=won, press="fire"), dict(when=menu + [is_("MSEL", 1)], press="fire"), dict(when=menu, press="down")],
                    done=[is_("room", S["ROOM_CODE"]), is_("QST", S["QS_FIX"], S["QS_DONE"])], message=[S["RAM_QR"], page()])
    if game == "wake-diver":
        # Home, or up without the salvage: a dive that runs out of air has no log. Fire goes to the title, on YOUR DIVE LOG, and fire again to the code.
        over, log = [is_("room", 0), is_("desc", 0), is_("state", 2, 3)], [is_("room", 0), is_("desc", S["TITLE"]), is_("item", S["ITEM_LOG"])]
        return dict(over=[over], keys=[dict(when=over, press="fire"), dict(when=log, press="fire")],
                    done=[is_("room", S["ROOM_LOG"]), is_("QST", S["QS_FIX"], S["QS_DONE"])], message=[S["RAM_QR"], page()],
                    making="Your dive is being written in the log...", ready="Your dive log is ready. It opens in a new tab, and you can keep it there.")
    if game == "last-lamp-down":
        # The ledger, which comes by itself after the last furnace, and from the town at any time. Fire goes on to the code.
        card = [is_("room", S["R_CARD"])]
        return dict(over=[card], keys=[dict(when=card, press="fire")], done=[is_("room", S["R_REPQR"]), is_("QST", S["QS_FIX"], S["QS_DONE"])], message=[S["RAM_QR"], page()],
                    making="Your Lamplighter’s Log is being written...", ready="Your report is ready. It opens in a new tab, and you can keep it there.")
    raise KeyError(game)


def main(names):
    for game in names or WHERE:
        built, live, out = (os.path.join(STUDIO, FOLDER.get(game, game), p) for p in WHERE[game])
        if open(built + ".bin", "rb").read() != open(live, "rb").read():
            sys.exit(f"{game}: the cartridge in {WHERE[game][0]}.bin is not the one on the page")
        syms = {m[1]: int(m[2], 16) for m in re.finditer(r"^(\w+)\s+([0-9a-f]{4})\b", open(built + ".sym").read(), re.M)}
        with open(os.path.join(out, "report.json"), "w") as f:
            f.write(json.dumps(spec(game, syms)) + "\n")
        for name in ("report-worker.js", "report-button.js"):
            shutil.copyfile(os.path.join(HERE, "built", name), os.path.join(out, name))
        print(f"{game}: report.json, report-worker.js, report-button.js")


if __name__ == "__main__":
    main(sys.argv[1:])
