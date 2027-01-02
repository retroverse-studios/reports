PYPY ?= python3
PY ?= python3
.PHONY: button descents riderules rides divestudy eightdives diverules dives partyrules parties runrules runs show samples towns worlds tales deeps heroes books cases asking eightcases study eight lands counties countystudy eightcounties rules realms realmstudy eightrealms arcaderules arcadestudy eightarcades arcades parkrules parkstudy eightparks parks fieldrules fields fieldstudy eightfields linerules lines linestudy linecourse eightlines roadrules roads roadstudy roadcourse eighttowns islerules isles islestudy islecourse eightislands voyagerules voyages pages test
show:           ## the site on this computer
	python3 -B tools/serve.py
samples:        ## play the simulated towns again
	python3 -B tools/simulate.py
towns:          ## the simulated towns as a book for the game's own site, beside this repo
	python3 -B tools/towns.py
worlds:         ## the decks of Many Worlds, from the repo beside this one
	python3 -B tools/worlds.py
tales:          ## play the simulated tales of Many Worlds again
	python3 -B tools/tales.py
deeps:          ## the rules of Phosphor Deep, from the repo beside this one
	python3 -B tools/heroes.py rules
heroes:         ## play the simulated heroes of Phosphor Deep again
	python3 -B tools/heroes.py
books:          ## the books of Please Go On, from the repo beside this one
	python3 -B tools/cases.py books
cases:          ## close the simulated cases of Please Go On again
	python3 -B tools/cases.py
asking:         ## what those cases can teach, about a minute
	python3 -B tools/asking.py
eightcases:     ## the simulated cases as a book for the game's own site
	python3 -B tools/eightcases.py
study:          ## what those heroes can teach (PYPY=pypy3 is about ten times faster)
	$(PYPY) tools/study.py heroes
	$(PYPY) tools/study.py others
	$(PYPY) tools/study.py many 1000
eight:          ## the simulated heroes as a book for the game's own site
	python3 -B tools/eight.py
lands:          ## the lands of County Seat, from the repo beside this one
	python3 -B tools/counties.py lands
counties:       ## play the simulated games of County Seat again
	python3 -B tools/counties.py
countystudy:    ## what those games can teach, about ten minutes on a quiet computer
	python3 -B tools/county_study.py chances 100
	python3 -B tools/county_study.py changes 200
	python3 -B tools/county_study.py habits 100
eightcounties:  ## the simulated games as a book, a draft in build/ (add publish to the command for the game's own site)
	python3 -B tools/eightcounties.py
rules:          ## the lands and rules of Stake & Claim, from the repo beside this one
	python3 -B tools/realms.py lands
realms:         ## play the simulated games of Stake & Claim again
	python3 -B tools/realms.py
realmstudy:     ## what those games can teach, about ten minutes on a quiet computer
	python3 -B tools/realm_study.py chances 200
	python3 -B tools/realm_study.py changes 400
	python3 -B tools/realm_study.py habits 6
	python3 -B tools/realm_study.py rivals 6
eightrealms:    ## the simulated games as a book, a draft in build/ (add publish to the command for the game's own site)
	python3 -B tools/eightrealms.py
arcadestudy:   ## what those games can teach, about half an hour
	python3 -B tools/arcade_study.py changes
	python3 -B tools/arcade_study.py chances
	python3 -B tools/arcade_study.py habits
eightarcades:  ## the simulated games as a guide, a draft in build/ (add publish to the command for the game's own site)
	python3 -B tools/eightarcades.py
parkrules:      ## the rules of Paddock and its animals, from the keepers repo beside this one
	python3 -B tools/parks.py rules
parkstudy:     ## what those games can teach, about ten minutes with PyPy (make parkstudy PY=pypy3), two hours without
	$(PY) -B tools/park_study.py changes
	$(PY) -B tools/park_study.py chances 60
	$(PY) -B tools/park_study.py habits 300
eightparks:    ## the simulated games as a guide, a draft in build/ (add publish to the command for the game's own site)
	python3 -B tools/eightparks.py
parks:          ## play the simulated games of Paddock again
	python3 -B tools/parks.py
fieldrules:     ## the rules of Airfield and its planes, from the keepers repo beside this one
	python3 -B tools/fields.py rules
fields:         ## play the simulated games of Airfield again (make fields PY=pypy3 is about ten times faster)
	$(PY) -B tools/fields.py
linerules:      ## the rules of Junction and its engines, from the keepers repo beside this one
	python3 -B tools/lines.py rules
lines:          ## play the simulated games of Junction again (make lines PY=pypy3 is about ten times faster)
	$(PY) -B tools/lines.py
linestudy:      ## what one habit at a time is worth in Junction, about five minutes with PyPy (make linestudy PY=pypy3)
	$(PY) -B tools/line_study.py 100
linecourse:     ## what the eight simulated games of Junction can teach, about a quarter of an hour with PyPy (make linecourse PY=pypy3)
	$(PY) -B tools/line_course.py changes
	$(PY) -B tools/line_course.py chances
	$(PY) -B tools/line_course.py habits
eightlines:     ## the simulated games as a guide, a draft in build/ (add publish to the command for the game's own site)
	python3 -B tools/eightlines.py
roadrules:      ## the rules of Roadside and its buildings, from the keepers repo beside this one
	python3 -B tools/roads.py rules
roads:          ## play the simulated games of Roadside again (make roads PY=pypy3 is about ten times faster)
	$(PY) -B tools/roads.py
roadstudy:      ## what one habit at a time is worth in Roadside, about a quarter of an hour with PyPy (make roadstudy PY=pypy3)
	$(PY) -B tools/road_study.py 100
roadcourse:     ## what the eight simulated games of Roadside can teach, about an hour with PyPy (make roadcourse PY=pypy3)
	$(PY) -B tools/road_course.py changes
	$(PY) -B tools/road_course.py chances
	$(PY) -B tools/road_course.py habits
eighttowns:     ## the simulated games as a guide, a draft in build/ (add publish to the command for the game's own site)
	python3 -B tools/eighttowns.py
islerules:      ## the rules of Island and its buildings, from the keepers repo beside this one
	python3 -B tools/isles.py rules
isles:          ## play the simulated games of Island again (make isles PY=pypy3 is about ten times faster)
	$(PY) -B tools/isles.py
islestudy:      ## what one habit at a time is worth in Island, about a quarter of an hour with PyPy (make islestudy PY=pypy3)
	$(PY) -B tools/isle_study.py 60
islecourse:     ## what the eight simulated games of Island can teach, about an hour with PyPy (make islecourse PY=pypy3)
	$(PY) -B tools/isle_course.py changes
	$(PY) -B tools/isle_course.py chances
	$(PY) -B tools/isle_course.py habits
	$(PY) -B tools/isle_course.py rare 1000 both mood
	$(PY) -B tools/isle_course.py rare 500 "both, slow" "mood, slow" "both, slow, food late" "mood, slow, food late" "both, very slow" "mood, very slow"
eightislands:   ## the simulated games as a guide, a draft in build/ (add publish to the command for the game's own site)
	python3 -B tools/eightislands.py
arcaderules:    ## the rules of Arcade, from the keepers repo beside this one
	python3 -B tools/arcades.py rules
arcades:        ## play the simulated games of Arcade again
	python3 -B tools/arcades.py
fieldstudy:     ## what those games can teach, about ten minutes with PyPy (make fieldstudy PY=pypy3)
	$(PY) -B tools/field_study.py changes
	$(PY) -B tools/field_study.py chances
	$(PY) -B tools/field_study.py habits
eightfields:    ## the simulated games as a guide, a draft in build/ (add publish to the command for the game's own site)
	python3 -B tools/eightfields.py
voyagerules:    ## the galaxy of Long Haul, from the repo beside this one
	python3 -B tools/voyages.py rules
voyages:        ## fly the simulated voyages of Long Haul again (make voyages PY=pypy3 takes five seconds, and python3 some minutes)
	$(PY) -B tools/voyages.py
runrules:       ## the places of Points & Crossings, from the repo beside this one (`make` there first)
	python3 -B tools/runs.py rules
runs:           ## play the simulated runs of Points & Crossings again, on the cartridge itself, some minutes
	python3 -B tools/runs.py play
	python3 -B tools/runs.py
partyrules:     ## the sweets, games and bags of Pick & Mix, from the repo beside this one
	python3 -B tools/parties.py rules
parties:        ## make up the parties of Pick & Mix again
	python3 -B tools/parties.py
build/runs.json:
	python3 -B tools/runs.py play
diverules:      ## the wrecks of Wake Diver, from the repo beside this one
	python3 -B tools/dives.py rules
dives:          ## make the simulated dives of Wake Diver again, about ten seconds
	python3 -B tools/dives.py
divestudy:      ## what the eight simulated dives of Wake Diver can teach, about half an hour
	python3 -B tools/dive_legs.py
	python3 -B tools/dive_study.py habits
	python3 -B tools/dive_study.py changes
	python3 -B tools/dive_study.py chances
	python3 -B tools/dive_study.py plans
eightdives:     ## the simulated dives as a book, a draft in build/ (add publish to the command for the game's own site)
	python3 -B tools/eightdives.py
pages:          ## AI-USE.md as a page of the site
	node ../landing-kit/pages.mjs
test: samples tales heroes cases counties realms arcades parks fields lines roads isles voyages parties dives descents build/runs.json
	node tests/test.mjs
	node tests/tales.mjs
	node tests/heroes.mjs
	node tests/cases.mjs
	node tests/counties.mjs
	node tests/realms.mjs
	node tests/arcades.mjs
	node tests/parks.mjs
	node tests/fields.mjs
	node tests/lines.mjs
	node tests/roads.mjs
	node tests/isles.mjs
	node tests/voyages.mjs
	node tests/runs.mjs
	node tests/parties.mjs
	node tests/dives.mjs
	node tests/rides.mjs
	node tests/descents.mjs
	node tests/surveys.mjs
riderules:      ## the basin and the stories of Last Spur, from the repo beside this one
	python3 -B tools/rides.py rules
rides:          ## ride the simulated rides of Last Spur again
	python3 -B tools/rides.py
descents:       ## the simulated descents of Last Lamp Down again, a second
	python3 -B tools/descents.py
button:         ## "Open my report" for the games' own pages, in the repos beside this one
	cd button && npm run build && python3 -B games.py
