.PHONY: show samples towns worlds tales pages test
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
pages:          ## AI-USE.md as a page of the site
	node ../landing-kit/pages.mjs
test: samples tales
	node tests/test.mjs
	node tests/tales.mjs
