#include "common/iteration.hpp"
namespace group89::parallel {
void atomic(State& s) {
    #pragma omp parallel num_threads(s.o.threads)
    {
        #pragma omp single
        s.actual = omp_get_num_threads();
        #pragma omp for schedule(runtime)
        for (std::size_t i=0; i<s.x.n; ++i) {
            const auto c = s.nearest(i); s.labels[i] = c;
            #pragma omp atomic update
            s.counts[c]++;
            for (std::size_t j=0; j<s.x.d; ++j) {
                const double value = s.point(i,j);
                #pragma omp atomic update
                s.sums[c*s.x.d+j] += value;
            }
        }
    }
}
}
