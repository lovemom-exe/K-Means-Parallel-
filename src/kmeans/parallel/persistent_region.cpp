#include "common/iteration.hpp"
namespace group89::parallel {
void persistent_region(State& s, KMeansResult& result) {
    const auto kd=s.o.k*s.x.d;
    std::vector<double> sums(std::size_t(s.o.threads)*kd);
    std::vector<std::size_t> counts(std::size_t(s.o.threads)*s.o.k);
    bool done=false, invalid=false;
    double trace=0;
    auto phase=Clock::now();
    #pragma omp parallel num_threads(s.o.threads) shared(done,invalid,trace,phase)
    {
        const auto t=std::size_t(omp_get_thread_num());
        #pragma omp single
        s.actual=omp_get_num_threads();
        for(int iteration=0;iteration<s.o.max_iter;++iteration) {
            std::fill(sums.begin()+t*kd,sums.begin()+(t+1)*kd,0);
            std::fill(counts.begin()+t*s.o.k,counts.begin()+(t+1)*s.o.k,0);
            #pragma omp single
            phase=Clock::now();
            #pragma omp for schedule(runtime)
            for(std::size_t i=0;i<s.x.n;++i) {
                const auto c=s.nearest(i); s.labels[i]=c; ++counts[t*s.o.k+c];
                for(std::size_t j=0;j<s.x.d;++j) sums[t*kd+c*s.x.d+j]+=s.point(i,j);
            }
            #pragma omp single
            {
                s.timing.assignment_ms+=elapsed_ms(phase,Clock::now());
                phase=Clock::now();
                double shift=0;
                std::size_t total=0;
                for(std::size_t c=0;c<s.o.k;++c) {
                    std::size_t count=0;
                    for(int worker=0;worker<s.actual;++worker) count+=counts[worker*s.o.k+c];
                    total+=count;
                    double displacement=0;
                    for(std::size_t j=0;j<s.x.d;++j) {
                        double sum=0;
                        for(int worker=0;worker<s.actual;++worker) sum+=sums[worker*kd+c*s.x.d+j];
                        const auto index=c*s.x.d+j;
                        const double next=count ? sum/count : s.centers[index];
                        const auto delta=next-s.centers[index]; displacement+=delta*delta;
                        if(!std::isfinite(next)) invalid=true;
                        s.centers[index]=next;
                    }
                    shift=std::max(shift,std::sqrt(displacement));
                }
                if(total!=s.x.n || !std::isfinite(shift)) invalid=true;
                result.iterations=iteration+1;
                result.converged=shift<=s.o.tol && !invalid;
                done=(result.converged && !s.o.fixed_iterations) || invalid;
                trace=0;
                s.timing.merge_update_ms+=elapsed_ms(phase,Clock::now());
            }
            #pragma omp for schedule(runtime) reduction(+:trace)
            for(std::size_t i=0;i<s.x.n;++i)
                for(std::size_t j=0;j<s.x.d;++j) {
                    const double delta=s.point(i,j)-s.centers[s.labels[i]*s.x.d+j]; trace+=delta*delta;
                }
            #pragma omp single
            {
                if(!std::isfinite(trace)) {invalid=true;done=true;}
                result.inertia_trace->push_back(trace);
            }
            if(done) break;
        }
    }
    if(invalid) throw std::overflow_error("persistent reduction/SSE overflow");
}
}
