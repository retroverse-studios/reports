"""What a Lot & Block report's link holds after the #. The cartridge will
write the same letters, and site/games/lot-and-block/link.js reads them.

The first letter is the game: A is Lot & Block. Then bytes, six bits a
letter, in the letters of SAFE:

  0      a number picked by chance as the town is founded
  1      land (3 bits), level (2), focus (2), bankrupt (1)
  2      the land's number, for a random or numbered land
  3      the year now
  4      the year it became a city, or 0
  5      years kept, 0 to 25 (5 bits), the final grade (3 bits: A is 0, F is 4, 7 is not given yet)
  6      halvings of the people's bars (3 bits), and of the money's (3 bits), 2 bits spare
  7, 8   the people now, high byte first
  9, 10  the money now
  11-16  eight letters of two grades each: money, safety, health, learning, fun for
         year 5, then for year 15, then for the last year kept. 5 is no grade, 7 is a year not reached
  17-    three bytes a year: people halved, money halved, and events:
         fires 0 to 3 (2 bits), flood 0 to 2 (2), windfall 0 to 3 (2), a loss (1), in debt (1)

Twenty-five years are 124 letters, which is what the fine QR code has room for.
"""
SAFE = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
GAME = "A"


def halvings(values):
    """How often to halve the numbers so that the largest fits a byte."""
    k = 0
    while max(values, default=0) >> k > 255:
        k += 1
    return k


def grades(year):
    """A kept year's five grades, in the charts' order."""
    park, safety, school, health = year["subj"]
    return [5 if g is None else g for g in (year["grade"], safety, health, school, park)]


def pack(r):
    years = r["years"]
    kp, km = halvings([y["pop"] for y in years]), halvings([y["funds"] for y in years])
    out = [r["chance"], r["land"] << 5 | r["level"] << 3 | r["focus"] << 1 | r["bankrupt"], r["number"], min(255, r["year"]), r["city"],
           len(years) << 3 | (7 if r["final"] is None else r["final"]), kp << 5 | km << 2,
           r["people"] >> 8, r["people"] & 255, r["money"] >> 8, r["money"] & 255]
    g = []
    for n in (5, 15, len(years)):
        g += grades(years[n - 1]) if 0 < n <= len(years) else [7] * 5
    bits = "".join(f"{v:03b}" for v in g) + "000"
    out += [int(bits[i:i + 8], 2) for i in range(0, 48, 8)]
    for y in years:
        out += [y["pop"] >> kp, y["funds"] >> km, min(3, y["fires"]) << 6 | y["flood"] << 4 | y["luck"] << 2 | y["loss"] << 1 | (1 if y["debt"] else 0)]
    bits = "".join(f"{v:08b}" for v in out)
    bits += "0" * (-len(bits) % 6)
    return GAME + "".join(SAFE[int(bits[i:i + 6], 2)] for i in range(0, len(bits), 6))
