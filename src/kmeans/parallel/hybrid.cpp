#include "common/iteration.hpp"
#include <cstdint>

namespace group89::parallel {
namespace {
// C++17 over-aligned elements keep adjacent workers off the same cache line.
struct alignas(64) Scratch {
    std::vector<double> sum_buffer, row;
    std::vector<std::size_t> count_buffer;
    double* sums=nullptr;
    std::size_t* counts=nullptr;
    template<class T> static T* padded(std::vector<T>& v,std::size_t n) {
        v.resize(n+64/sizeof(T));
#ifdef K89_UNALIGNED
        // Same allocation size, but without requesting 64-byte alignment.
        return v.data();
#else
        void* p=v.data();
        std::size_t bytes=v.size()*sizeof(T);
        return static_cast<T*>(std::align(64,n*sizeof(T),p,bytes));
#endif
    }
};
using Team = std::vector<Scratch>;

template<class T>
std::size_t closest(const T* point, const double* centers, std::size_t d,
                    std::size_t k, double& minimum) {
    std::size_t best=0;
    minimum=std::numeric_limits<double>::infinity();
    for(std::size_t c=0;c<k;++c) {
        double sum=0;
        const double* center=centers+c*d;
#ifndef K89_NO_SIMD
        #pragma omp simd reduction(+:sum)
#endif
        for(std::size_t j=0;j<d;++j) {
            const double diff=double(point[j])-center[j];
            sum+=diff*diff;
        }
        if(sum<minimum) {minimum=sum;best=c;}
    }
    return best;
}

template<class T>
double visit(State& s, Scratch& work, const T* row, std::size_t i, bool final) {
    double distance;
    const auto c=closest(row,s.centers.data(),s.x.d,s.o.k,distance);
    s.labels[i]=c;
#ifndef K89_UNFUSED
    if(!final) {
        ++work.counts[c];
        double* sum=work.sums+c*s.x.d;
        for(std::size_t j=0;j<s.x.d;++j) sum[j]+=double(row[j]);
    }
#else
    (void)work;
#endif
    return final ? distance : 0;
}
}

double hybrid(State& s, bool final) {
    const auto d=s.x.d, k=s.o.k;
#ifdef K89_FRESH
    s.cache_sums.reset();
#endif
    if(!s.cache_sums) {
        auto team=std::make_shared<Team>(s.o.threads);
        for(auto& w:*team) {
            w.sums=Scratch::padded(w.sum_buffer,k*d);
            w.counts=Scratch::padded(w.count_buffer,k); w.row.resize(d);
        }
        s.cache_sums=team;
    }
    auto& team=*static_cast<Team*>(s.cache_sums.get());
    double inertia=0;
#ifdef K89_TILE
    constexpr std::size_t tile=K89_TILE;
    static_assert(tile>0);
#else
    constexpr std::size_t tile=128;
#endif
    #pragma omp parallel num_threads(s.o.threads) reduction(+:inertia)
    {
        auto& work=team[omp_get_thread_num()];
        if(!final) {
            std::fill_n(work.sums,k*d,0.);
            std::fill_n(work.counts,k,std::size_t(0));
        }
        #pragma omp single
        s.actual=omp_get_num_threads();
        #pragma omp for schedule(runtime)
        for(std::size_t start=0;start<s.x.n;start+=tile) {
            const auto end=std::min(start+tile,s.x.n);
            for(auto i=start;i<end;++i) {
                if(!s.x.storage)
                    inertia+=visit(s,work,s.x.points.data()+i*d,i,final);
#ifndef K89_GENERIC
                else if(s.x.storage->contiguous_u8)
                    inertia+=visit(s,work,s.x.storage->u8+i*d,i,final);
#endif
                else {
                    // Decode non-contiguous storage once per point, not K times.
                    for(std::size_t j=0;j<d;++j) work.row[j]=s.point(i,j);
                    inertia+=visit(s,work,work.row.data(),i,final);
                }
            }
        }
        if(!final) {
#ifdef K89_UNFUSED
            // Same N partition, separate read pass after label assignment.
            #pragma omp for schedule(runtime)
            for(std::size_t start=0;start<s.x.n;start+=tile) {
                for(auto i=start;i<std::min(start+tile,s.x.n);++i) {
                    const auto c=s.labels[i];
                    ++work.counts[c];
                    for(std::size_t j=0;j<d;++j) work.sums[c*d+j]+=s.point(i,j);
                }
            }
#endif
#ifdef K89_SERIALMERGE
            #pragma omp single
#else
            #pragma omp for schedule(static)
#endif
            for(std::size_t c=0;c<k;++c) {
                for(int t=0;t<s.actual;++t) {
                    s.counts[c]+=team[t].counts[c];
                    for(std::size_t j=0;j<d;++j) s.sums[c*d+j]+=team[t].sums[c*d+j];
                }
            }
        }
    }
    return inertia;
}
}
