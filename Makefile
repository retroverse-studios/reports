.PHONY: show phone samples test
show:           ## the reports of simulated towns, on this computer
	python3 -B tools/serve.py
phone:          ## the same, with QR codes a phone on the same Wi-Fi can scan
	python3 -B tools/serve.py --phone
samples:
	python3 -B tools/simulate.py
test: samples
	node tests/test.mjs
