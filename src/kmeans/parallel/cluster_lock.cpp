#include "common/iteration.hpp"
namespace group89::parallel {
namespace {
struct Locks {
    std::vector<omp_lock_t> values;
    explicit Locks(std::size_t k): values(k) { for (auto& l: values) omp_init_lock(&l); }
    ~Locks() { for (auto& l: values) omp_destroy_lock(&l); }
    Locks(const Locks&) = delete;
    Locks& operator=(const Locks&) = delete;
};
}
void cluster_lock(State& s) {
    Locks locks(s.o.k);
    #pragma omp parallel num_threads(s.o.threads)
    {
        #pragma omp single
        s.actual = omp_get_num_threads();
        #pragma omp for schedule(runtime)
        for (std::size_t i=0; i<s.x.n; ++i) {
            const auto c = s.nearest(i); s.labels[i] = c;
            omp_set_lock(&locks.values[c]);
            s.add(i,c);
            omp_unset_lock(&locks.values[c]);
        }
    }
}
}
