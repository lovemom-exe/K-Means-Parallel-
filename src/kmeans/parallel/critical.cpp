#include "common/iteration.hpp"
namespace group89::parallel {
void critical(State& s) {
    #pragma omp parallel num_threads(s.o.threads)
    {
        #pragma omp single
        s.actual = omp_get_num_threads();
        #pragma omp for schedule(runtime)
        for (std::size_t i=0; i<s.x.n; ++i) {
            const auto c = s.nearest(i); s.labels[i] = c;
            #pragma omp critical(group89_kmeans_accumulate)
            s.add(i,c);
        }
    }
}
}
