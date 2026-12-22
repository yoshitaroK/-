ISPC=ispc --target=avx512skx-x16 -O3 --opt=fast-math --math-lib=fast --pic --woff
all: film
city.o city_ispc.h: city.ispc common.isph
	$(ISPC) city.ispc -o city.o -h city_ispc.h
sky.o sky_ispc.h: sky.ispc common.isph
	$(ISPC) sky.ispc -o sky.o -h sky_ispc.h
main.o: main.cpp city_ispc.h sky_ispc.h
	g++ -O2 -march=native -ffast-math -std=c++17 -c main.cpp -o main.o
film: main.o city.o sky.o
	g++ main.o city.o sky.o -o film -lpthread
