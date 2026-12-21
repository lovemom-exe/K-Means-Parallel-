#include "common/iteration.hpp"
namespace group89::parallel {
void blocked(State& s) {
    constexpr std::size_t block=256;
    const auto kd=s.o.k*s.x.d;
    std::vector<double> sums(std::size_t(s.o.threads)*kd);
    std::vector<std::size_t> counts(std::size_t(s.o.threads)*s.o.k);
    #pragma omp parallel num_threads(s.o.threads)
    {
        const auto t=std::size_t(omp_get_thread_num());
        #pragma omp single
        s.actual=omp_get_num_threads();
        #pragma omp for schedule(runtime)
        for (std::size_t b=0;b<(s.x.n+block-1)/block;++b) {
            const auto end=std::min(s.x.n,(b+1)*block);
            // Point blocks bound working set; every point still visits every centroid.
            for(std::size_t i=b*block;i<end;++i) {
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
