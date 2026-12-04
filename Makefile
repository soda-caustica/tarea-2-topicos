CXX = g++
CXXFLAGS = -O2 -std=c++17 -Wall

all: verify exact_ref sketch_intervals compare_traces top_contributors

verify: verify_main.cpp cauchy.cpp cache.cpp exact.cpp cauchy.h cache.h exact.h
	$(CXX) $(CXXFLAGS) -o $@ verify_main.cpp cauchy.cpp cache.cpp exact.cpp

exact_ref: reference.cpp exact.cpp record.h exact.h
	$(CXX) $(CXXFLAGS) -o $@ reference.cpp exact.cpp

sketch_intervals: stream_intervals.cpp cauchy.cpp cache.cpp record.h cauchy.h cache.h
	$(CXX) $(CXXFLAGS) -o $@ stream_intervals.cpp cauchy.cpp cache.cpp

compare_traces: compare.cpp cauchy.cpp cache.cpp record.h cauchy.h cache.h
	$(CXX) $(CXXFLAGS) -o $@ compare.cpp cauchy.cpp cache.cpp

top_contributors: topk_contrib.cpp record.h
	$(CXX) $(CXXFLAGS) -o $@ topk_contrib.cpp

clean:
	rm -f verify exact_ref sketch_intervals compare_traces top_contributors
