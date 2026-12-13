#include "common/iteration.hpp"
namespace group89::parallel {
void fused_reduction(State& s) {
    const auto kd=s.o.k*s.x.d;
    std::vector<double> sums(std::size_t(s.o.threads)*kd);
    std::vector<std::size_t> counts(std::size_t(s.o.threads)*s.o.k);
    #pragma omp parallel num_threads(s.o.threads)
    {
        const auto t=std::size_t(omp_get_thread_num());
        #pragma omp single
        s.actual=omp_get_num_threads();
        #pragma omp for schedule(runtime)
        for (std::size_t i=0;i<s.x.n;++i) {
            const auto c=s.nearest(i); s.labels[i]=c; ++counts[t*s.o.k+c];
            for (std::size_t j=0;j<s.x.d;++j) sums[t*kd+c*s.x.d+j]+=s.point(i,j);
        }
    }
    const auto merge=Clock::now();
    #pragma omp parallel for num_threads(s.o.threads) schedule(static)
    for (std::size_t c=0;c<s.o.k;++c) {
        for (int t=0;t<s.actual;++t) {
            s.counts[c]+=counts[t*s.o.k+c];
            for (std::size_t j=0;j<s.x.d;++j) s.sums[c*s.x.d+j]+=sums[t*kd+c*s.x.d+j];
        }
    }
    s.timing.merge_update_ms+=elapsed_ms(merge,Clock::now());
}
}
