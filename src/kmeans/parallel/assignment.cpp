#include "common/iteration.hpp"
namespace group89::parallel {
void assignment(State& s) {
    auto start = Clock::now();
    #pragma omp parallel num_threads(s.o.threads)
    {
        #pragma omp single
        s.actual = omp_get_num_threads();
        #pragma omp for schedule(runtime)
        for (std::size_t i=0; i<s.x.n; ++i) s.labels[i] = s.nearest(i);
    }
    s.timing.assignment_ms += elapsed_ms(start, Clock::now());
    start = Clock::now();
    for (std::size_t i=0; i<s.x.n; ++i) s.add(i,s.labels[i]);
    s.timing.accumulation_ms += elapsed_ms(start, Clock::now());
}
}
