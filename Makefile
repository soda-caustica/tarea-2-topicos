CXX = g++
CXXFLAGS = -O2 -std=c++17 -Wall

all: verify exact_ref sketch_intervals compare_traces

verify: main_verify.cpp cauchy.cpp cache.cpp exact.cpp cauchy.h cache.h exact.h
	$(CXX) $(CXXFLAGS) -o $@ main_verify.cpp cauchy.cpp cache.cpp exact.cpp

exact_ref: exact_ref.cpp exact.cpp record.h exact.h
	$(CXX) $(CXXFLAGS) -o $@ exact_ref.cpp exact.cpp

sketch_intervals: sketch_intervals.cpp cauchy.cpp cache.cpp record.h cauchy.h cache.h
	$(CXX) $(CXXFLAGS) -o $@ sketch_intervals.cpp cauchy.cpp cache.cpp

compare_traces: compare_traces.cpp cauchy.cpp cache.cpp record.h cauchy.h cache.h
	$(CXX) $(CXXFLAGS) -o $@ compare_traces.cpp cauchy.cpp cache.cpp

clean:
	rm -f verify exact_ref sketch_intervals compare_traces
