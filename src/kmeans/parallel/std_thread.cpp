#include "common/iteration.hpp"
#include <thread>
namespace group89::parallel {
void std_thread(State& s) {
    const auto kd=s.o.k*s.x.d;
    std::vector<double> sums(std::size_t(s.o.threads)*kd);
    std::vector<std::size_t> counts(std::size_t(s.o.threads)*s.o.k);
    std::vector<std::thread> workers;
    workers.reserve(s.o.threads);
    auto work=[&](int t) {
        // Overflow-safe quotient/remainder partition, including P>N.
        const auto q=s.x.n/s.o.threads, r=s.x.n%s.o.threads;
        const auto begin=q*t+std::min(std::size_t(t),r);
        const auto end=begin+q+(std::size_t(t)<r);
        for(auto i=begin;i<end;++i) {
            const auto c=s.nearest(i); s.labels[i]=c; ++counts[t*s.o.k+c];
            for(std::size_t j=0;j<s.x.d;++j) sums[t*kd+c*s.x.d+j]+=s.point(i,j);
        }
    };
    try { for(int t=0;t<s.o.threads;++t) workers.emplace_back(work,t); }
    catch (...) { for(auto& thread:workers) thread.join(); throw; }
    for(auto& thread:workers) thread.join();
    s.actual=s.o.threads;
    for(int t=0;t<s.actual;++t) {
        for(std::size_t c=0;c<s.o.k;++c) s.counts[c]+=counts[t*s.o.k+c];
        for(std::size_t j=0;j<kd;++j) s.sums[j]+=sums[t*kd+j];
    }
}
double thread_objective(State& s,bool final_assignment) {
    std::vector<double> partial(s.o.threads);
    std::vector<std::thread> workers;
    workers.reserve(s.o.threads);
    auto work=[&](int t) {
        const auto q=s.x.n/s.o.threads,r=s.x.n%s.o.threads;
        const auto begin=q*t+std::min(std::size_t(t),r),end=begin+q+(std::size_t(t)<r);
        double sum=0;
        for(auto i=begin;i<end;++i) {
            if(final_assignment) {
                double distance;
                s.labels[i]=s.nearest(i,&distance);sum+=distance;
            } else for(std::size_t j=0;j<s.x.d;++j) {
                const double delta=s.point(i,j)-s.centers[s.labels[i]*s.x.d+j];sum+=delta*delta;
            }
        }
        partial[t]=sum;
    };
    try {for(int t=0;t<s.o.threads;++t) workers.emplace_back(work,t);}
    catch (...) {for(auto& thread:workers) thread.join();throw;}
    for(auto& thread:workers) thread.join();
    double total=0;for(const auto value:partial) total+=value;
    s.actual=s.o.threads;
    return total;
}

}
