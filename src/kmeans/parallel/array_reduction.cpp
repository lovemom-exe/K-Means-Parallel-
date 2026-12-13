#include "common/iteration.hpp"
namespace group89::parallel {
void array_reduction(State& s) {
#if GROUP89_HAVE_ARRAY_REDUCTION
    const auto kd=s.o.k*s.x.d, k=s.o.k;
    double* sums=s.sums.data();
    std::size_t* counts=s.counts.data();
    #pragma omp parallel num_threads(s.o.threads) reduction(+:sums[:kd],counts[:k])
    {
        #pragma omp single
        s.actual=omp_get_num_threads();
        #pragma omp for schedule(runtime)
        for (std::size_t i=0;i<s.x.n;++i) {
            const auto c=s.nearest(i); s.labels[i]=c; ++counts[c];
            for (std::size_t j=0;j<s.x.d;++j) sums[c*s.x.d+j]+=s.point(i,j);
        }
    }
#else
    (void)s;
    throw std::runtime_error("SKIP: compiler lacks OpenMP array-section reduction");
#endif
}
}
