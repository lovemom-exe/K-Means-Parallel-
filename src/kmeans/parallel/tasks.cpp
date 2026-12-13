#include "common/iteration.hpp"
namespace group89::parallel {
void tasks(State& s) {
    const auto kd=s.o.k*s.x.d;
    std::vector<double> sums(std::size_t(s.o.threads)*kd);
    std::vector<std::size_t> counts(std::size_t(s.o.threads)*s.o.k);
    #pragma omp parallel num_threads(s.o.threads)
    {
        #pragma omp single
        {
            s.actual=omp_get_num_threads();
            #pragma omp taskloop grainsize(256)
            for(std::size_t i=0;i<s.x.n;++i) {
                // No task scheduling points while touching this worker's local buffer.
                const auto t=std::size_t(omp_get_thread_num());
                const auto c=s.nearest(i); s.labels[i]=c; ++counts[t*s.o.k+c];
                for(std::size_t j=0;j<s.x.d;++j) sums[t*kd+c*s.x.d+j]+=s.point(i,j);
            }
        }
    }
    for(int t=0;t<s.actual;++t) {
        for(std::size_t c=0;c<s.o.k;++c) s.counts[c]+=counts[t*s.o.k+c];
        for(std::size_t j=0;j<kd;++j) s.sums[j]+=sums[t*kd+j];
    }
}
}
