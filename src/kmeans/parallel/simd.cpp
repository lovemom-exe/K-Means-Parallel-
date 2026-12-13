#include "common/iteration.hpp"
namespace group89::parallel {
void simd(State& s) {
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
            std::size_t best=0;
            double minimum=std::numeric_limits<double>::infinity();
            for (std::size_t c=0;c<s.o.k;++c) {
                double distance=0;
#ifndef K89_NO_SIMD
                #pragma omp simd reduction(+:distance)
#endif
                for (std::size_t j=0;j<s.x.d;++j) {
                    const double delta=s.point(i,j)-s.centers[c*s.x.d+j]; distance+=delta*delta;
                }
                if(distance<minimum){minimum=distance;best=c;}
            }
            s.labels[i]=best; ++counts[t*s.o.k+best];
            for (std::size_t j=0;j<s.x.d;++j) sums[t*kd+best*s.x.d+j]+=s.point(i,j);
        }
    }
    for(int t=0;t<s.actual;++t) {
        for(std::size_t c=0;c<s.o.k;++c) s.counts[c]+=counts[t*s.o.k+c];
        for(std::size_t j=0;j<kd;++j) s.sums[j]+=sums[t*kd+j];
    }
}
}
