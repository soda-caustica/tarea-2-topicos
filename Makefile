CXX = g++
CXXFLAGS = -O2 -std=c++17 -Wall
SRC = src
BIN = bin

.PHONY: all clean

all: $(BIN)/verify $(BIN)/trace_info $(BIN)/distinct_dst $(BIN)/exact_ref \
     $(BIN)/sketch_intervals $(BIN)/compare_traces $(BIN)/compare_intervals \
     $(BIN)/exact_compare $(BIN)/top_contributors

$(BIN)/verify: $(SRC)/verify_main.cpp $(SRC)/cauchy.cpp $(SRC)/cache.cpp $(SRC)/cauchy.h $(SRC)/cache.h
	@mkdir -p $(BIN)
	$(CXX) $(CXXFLAGS) -o $@ $(SRC)/verify_main.cpp $(SRC)/cauchy.cpp $(SRC)/cache.cpp

$(BIN)/trace_info: $(SRC)/trace_info.cpp $(SRC)/record.h
	@mkdir -p $(BIN)
	$(CXX) $(CXXFLAGS) -o $@ $(SRC)/trace_info.cpp

$(BIN)/distinct_dst: $(SRC)/distinct_dst.cpp $(SRC)/record.h
	@mkdir -p $(BIN)
	$(CXX) $(CXXFLAGS) -o $@ $(SRC)/distinct_dst.cpp

$(BIN)/exact_ref: $(SRC)/reference.cpp $(SRC)/exact.cpp $(SRC)/record.h $(SRC)/exact.h
	@mkdir -p $(BIN)
	$(CXX) $(CXXFLAGS) -o $@ $(SRC)/reference.cpp $(SRC)/exact.cpp

$(BIN)/sketch_intervals: $(SRC)/stream_intervals.cpp $(SRC)/cauchy.cpp $(SRC)/cache.cpp $(SRC)/record.h $(SRC)/cauchy.h $(SRC)/cache.h
	@mkdir -p $(BIN)
	$(CXX) $(CXXFLAGS) -o $@ $(SRC)/stream_intervals.cpp $(SRC)/cauchy.cpp $(SRC)/cache.cpp

$(BIN)/compare_traces: $(SRC)/compare.cpp $(SRC)/cauchy.cpp $(SRC)/cache.cpp $(SRC)/record.h $(SRC)/cauchy.h $(SRC)/cache.h
	@mkdir -p $(BIN)
	$(CXX) $(CXXFLAGS) -o $@ $(SRC)/compare.cpp $(SRC)/cauchy.cpp $(SRC)/cache.cpp

$(BIN)/compare_intervals: $(SRC)/compare_intervals.cpp $(SRC)/cauchy.cpp $(SRC)/cache.cpp $(SRC)/record.h $(SRC)/cauchy.h $(SRC)/cache.h
	@mkdir -p $(BIN)
	$(CXX) $(CXXFLAGS) -o $@ $(SRC)/compare_intervals.cpp $(SRC)/cauchy.cpp $(SRC)/cache.cpp

$(BIN)/exact_compare: $(SRC)/exact_compare.cpp $(SRC)/exact.cpp $(SRC)/record.h $(SRC)/exact.h
	@mkdir -p $(BIN)
	$(CXX) $(CXXFLAGS) -o $@ $(SRC)/exact_compare.cpp $(SRC)/exact.cpp

$(BIN)/top_contributors: $(SRC)/topk_contrib.cpp $(SRC)/record.h
	@mkdir -p $(BIN)
	$(CXX) $(CXXFLAGS) -o $@ $(SRC)/topk_contrib.cpp

clean:
	rm -rf $(BIN)
