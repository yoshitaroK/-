ISPC=ispc --target=avx512skx-x16 -O3 --opt=fast-math --math-lib=fast --pic --woff
all: film
city.o city_ispc.h: city.ispc common.isph
	$(ISPC) city.ispc -o city.o -h city_ispc.h
sky.o sky_ispc.h: sky.ispc common.isph
	$(ISPC) sky.ispc -o sky.o -h sky_ispc.h
film: main.cpp city.o sky.o
	g++ -O3 -march=native -ffast-math -std=c++17 main.cpp city.o sky.o -o film -lpthread
