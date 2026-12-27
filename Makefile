.PHONY: show samples towns pages test
show:           ## the site on this computer
	python3 -B tools/serve.py
samples:        ## play the simulated towns again
	python3 -B tools/simulate.py
towns:          ## the simulated towns as a book for the game's own site, beside this repo
	python3 -B tools/towns.py
pages:          ## AI-USE.md as a page of the site
	node ../landing-kit/pages.mjs
test: samples
	node tests/test.mjs
