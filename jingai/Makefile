# 使い方: make B=出力先
B ?= build
CXX = g++ -std=c++20 -O3 -march=native -ffast-math -fopenmp -w -I$(B)
ISPC = ispc --target=avx512spr-x16 --pic -O3 --opt=fast-math --opt=disable-assertions
HDR = $(wildcard src/*.h src/*.isph)
$(B)/%.o: src/%.ispc $(HDR)
	@$(ISPC) -h $(B)/$*_ispc.h -o $@ $< 2>&1 | grep -A4 "Error" || true
$(B)/%: src/%.cpp $(B)/figure.o $(HDR)
	@$(CXX) -o $@ $< $(B)/figure.o
.PRECIOUS: $(B)/%.o
