#include "common/iteration.hpp"
namespace group89::parallel {
void local_reduction(State& s) {
    const auto kd = s.o.k*s.x.d;
    std::vector<double> sums(std::size_t(s.o.threads)*kd, 0);
    std::vector<std::size_t> counts(std::size_t(s.o.threads)*s.o.k, 0);
    auto start = Clock::now();
    #pragma omp parallel num_threads(s.o.threads)
    {
        #pragma omp single
        s.actual = omp_get_num_threads();
        #pragma omp for schedule(runtime)
        for (std::size_t i=0; i<s.x.n; ++i) s.labels[i] = s.nearest(i);
    }
    s.timing.assignment_ms += elapsed_ms(start,Clock::now());
    start = Clock::now();
    #pragma omp parallel num_threads(s.o.threads)
    {
        const auto t = std::size_t(omp_get_thread_num());
        // Dynamic teams can differ between the assignment and accumulation regions.
        #pragma omp single
        s.actual=omp_get_num_threads();
        #pragma omp for schedule(runtime)
        for (std::size_t i=0; i<s.x.n; ++i) {
            const auto c = s.labels[i]; ++counts[t*s.o.k+c];
            for (std::size_t j=0; j<s.x.d; ++j) sums[t*kd+c*s.x.d+j] += s.point(i,j);
        }
    }
    s.timing.accumulation_ms += elapsed_ms(start,Clock::now());
    start = Clock::now();
    for (int t=0; t<s.o.threads; ++t) {
        for (std::size_t j=0; j<kd; ++j) s.sums[j] += sums[t*kd+j];
        for (std::size_t c=0; c<s.o.k; ++c) s.counts[c] += counts[t*s.o.k+c];
    }
    s.timing.merge_update_ms += elapsed_ms(start,Clock::now());
}
}
