PY ?= python3
CXX ?= g++
SOLVER = font/solver

all: font
font:                 ## build both fonts and copy them into the site
	cd font && DEPTH=1 $(PY) build.py Othello 44 && cp Othello.woff2 ../docs/
	cd font && DEPTH=2 $(PY) build.py OthelloStrong 34 && cp OthelloStrong.woff2 ../docs/
	$(PY) tools/stamp.py
$(SOLVER)/%: $(SOLVER)/%.cpp $(SOLVER)/engine.h
	$(CXX) -std=c++17 -O3 -march=native $< -o $@ -lpthread
test: font $(SOLVER)/ref          ## full games against the reference engine
	cd font && DEPTH=1 SLOTS=44 $(PY) check.py Othello.ttf 200
	cd font && DEPTH=2 SLOTS=34 $(PY) check.py OthelloStrong.ttf 20
strength: $(SOLVER)/match         ## how both versions do against search opponents
	$(SOLVER)/match font/weights.txt 1 1000 44
	$(SOLVER)/match font/weights.txt 2 1000 34
figure: $(SOLVER)/explain         ## redraw the boards on the page
	$(PY) tools/draw_boards.py
serve:
	$(PY) -m http.server -d docs 8000
.PHONY: all font test strength figure serve
