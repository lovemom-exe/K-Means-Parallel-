#include "common/iteration.hpp"
#include <new>
namespace group89::parallel {
void cache_aware(State& s) {
    // Each thread begins on its own cache line. Aligned allocations have RAII lifetime.
    const auto kd=s.o.k*s.x.d, stride=(kd+7)/8*8, cs=(s.o.k+7)/8*8;
    const auto size=std::size_t(s.o.threads)*stride, count_size=std::size_t(s.o.threads)*cs;
    if(!s.cache_sums) s.cache_sums=std::shared_ptr<void>(
        ::operator new[](size*sizeof(double),std::align_val_t(64)),
        [](void* p){::operator delete[](p,std::align_val_t(64));});
    if(!s.cache_counts) s.cache_counts=std::shared_ptr<void>(
        ::operator new[](count_size*sizeof(std::size_t),std::align_val_t(64)),
        [](void* p){::operator delete[](p,std::align_val_t(64));});
    auto* local=static_cast<double*>(s.cache_sums.get());
    auto* counts=static_cast<std::size_t*>(s.cache_counts.get());
    std::fill(local,local+size,0);
    std::fill(counts,counts+count_size,0);
    #pragma omp parallel num_threads(s.o.threads)
    {
        const auto t=std::size_t(omp_get_thread_num());
        #pragma omp single
        s.actual=omp_get_num_threads();
        #pragma omp for schedule(runtime)
        for (std::size_t i=0;i<s.x.n;++i) {
            const auto c=s.nearest(i); s.labels[i]=c; ++counts[t*cs+c];
            for (std::size_t j=0;j<s.x.d;++j) local[t*stride+c*s.x.d+j]+=s.point(i,j);
        }
    }
    #pragma omp parallel for num_threads(s.o.threads) schedule(static)
    for (std::size_t c=0;c<s.o.k;++c) {
        for(int t=0;t<s.actual;++t) {
            s.counts[c]+=counts[t*cs+c];
            for(std::size_t j=0;j<s.x.d;++j) s.sums[c*s.x.d+j]+=local[t*stride+c*s.x.d+j];
        }
    }
}
}
