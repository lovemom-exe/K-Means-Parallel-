#include "common/iteration.hpp"
#include "group89/sequential.hpp"
#include <utility>

namespace group89 {
bool parallel_variant(const std::string& name) {
    return name=="assignment" || name=="critical" || name=="atomic" || name=="lock" || name=="local" || name=="array_reduction" || name=="fused_reduction" || name=="cache_aware" || name=="simd" || name=="blocked" || name=="std_thread" || name=="tasks" || name=="persistent" || name=="hybrid";
}
std::optional<KMeansResult> run_parallel_kmeans(const KMeansInput& x, const KMeansOptions& o) {
    using namespace parallel;
#if !GROUP89_HAVE_ARRAY_REDUCTION
    if (o.variant=="array_reduction") return std::nullopt;
#endif
    const auto start = Clock::now();
    const auto limit = std::numeric_limits<std::size_t>::max()/sizeof(double);
    if (!x.n || !x.d || !o.k || o.k>x.n || x.n>limit/x.d || o.k>limit/x.d ||
        o.threads<1 || std::size_t(o.threads)>limit/(o.k*x.d) || o.max_iter<1 ||
        !std::isfinite(o.tol) || o.tol<0 || !parallel_variant(o.variant))
        throw std::invalid_argument("invalid parallel K-means dimensions/options");
    if (x.storage) {
        if ((!x.storage->u8 && !x.storage->stream) || x.storage->rows!=x.n || x.storage->dimensions!=x.d || !x.points.empty())
            throw std::invalid_argument("invalid storage view");
    } else if (x.points.size()!=x.n*x.d) throw std::invalid_argument("invalid point shape");
    std::vector<double> centers;
    if (!x.initial_centers.empty()) {
        // The public initializers validate the point source when called below.
        for (const auto v:x.points) if (!std::isfinite(v)) throw std::invalid_argument("nonfinite point");
        if (x.initial_centers.size()!=o.k*x.d) throw std::invalid_argument("invalid center shape");
        centers = x.initial_centers;
    } else if (o.init == "random") {
        centers = init_random_centers(x, o.k, o.seed);
    } else if (o.init == "kmeans++") {
        centers = init_kmeans_pp_centers(x, o.k, o.seed);
    } else {
        throw std::invalid_argument("unsupported K-means initializer: " + o.init);
    }
    if (centers.size()!=o.k*x.d) throw std::invalid_argument("invalid center shape");
    for (const auto v:centers) if (!std::isfinite(v)) throw std::invalid_argument("nonfinite center");
    State s{x,o,std::move(centers),std::vector<double>(o.k*x.d),
            std::vector<std::size_t>(x.n),std::vector<std::size_t>(o.k)};
    KMeansResult result{};
    result.inertia_trace = std::vector<double>{};
    result.inertia_trace->reserve(o.max_iter);
    s.timing.init_ms = elapsed_ms(start,Clock::now());
    const auto loop = Clock::now();
    if (o.variant=="persistent") persistent_region(s,result);
    else for (int iteration=0; iteration<o.max_iter; ++iteration) {
        std::fill(s.sums.begin(),s.sums.end(),0);
        std::fill(s.counts.begin(),s.counts.end(),0);
        const auto phase = Clock::now();
        if (o.variant=="assignment") assignment(s);
        else if (o.variant=="critical") critical(s);
        else if (o.variant=="atomic") atomic(s);
        else if (o.variant=="lock") cluster_lock(s);
        else if (o.variant=="array_reduction") array_reduction(s);
        else if (o.variant=="fused_reduction") fused_reduction(s);
        else if (o.variant=="cache_aware") cache_aware(s);
        else if (o.variant=="simd") simd(s);
        else if (o.variant=="blocked") blocked(s);
        else if (o.variant=="hybrid") hybrid(s,false);
        else if (o.variant=="std_thread") std_thread(s);
        else if (o.variant=="tasks") tasks(s);
        else local_reduction(s);
        if (o.variant!="assignment" && o.variant!="local")
            s.timing.assignment_ms += elapsed_ms(phase,Clock::now()); // Fused scope.
        const auto update = Clock::now();
        double shift=0;
        std::size_t count=0;
        for (std::size_t c=0; c<o.k; ++c) {
            count += s.counts[c];
            double displacement=0;
            for (std::size_t j=0; j<x.d; ++j) {
                const auto index=c*x.d+j;
                const double next=s.counts[c] ? s.sums[index]/s.counts[c] : s.centers[index];
                if (!std::isfinite(next)) throw std::overflow_error("centroid accumulation overflow");
                const double delta=next-s.centers[index];
                displacement += delta*delta;
                s.centers[index]=next;
            }
            shift=std::max(shift,std::sqrt(displacement));
        }
        if (count!=x.n || !std::isfinite(shift)) throw std::overflow_error("invalid reduction/displacement");
        s.timing.merge_update_ms += elapsed_ms(update,Clock::now());
        // Trace objective for fixed labels and updated centers; included in iteration_wall.
        double trace=0;
        if(o.variant=="std_thread") trace=thread_objective(s,false);
        else {
        #pragma omp parallel for num_threads(o.threads) schedule(runtime) reduction(+:trace)
        for (std::size_t i=0; i<x.n; ++i)
            for (std::size_t j=0; j<x.d; ++j) {
                const auto delta=s.point(i,j)-s.centers[s.labels[i]*x.d+j]; trace+=delta*delta;
            }
        }
        if (!std::isfinite(trace)) throw std::overflow_error("SSE overflow");
        result.inertia_trace->push_back(trace);
        result.iterations=iteration+1;
        result.converged=shift<=o.tol;
        if (result.converged && !o.fixed_iterations) break;
    }
    s.timing.iteration_wall_ms=elapsed_ms(loop,Clock::now());
    const auto final=Clock::now();
    double inertia=0;
    if(o.variant=="std_thread") inertia=thread_objective(s,true);
    else if(o.variant=="hybrid") inertia=hybrid(s,true);
    else {
    #pragma omp parallel num_threads(o.threads) reduction(+:inertia)
    {
        #pragma omp single
        s.actual=omp_get_num_threads();
        #pragma omp for schedule(runtime)
        for (std::size_t i=0; i<x.n; ++i) {
            double distance; s.labels[i]=s.nearest(i,&distance); inertia+=distance;
        }
    }
    }
    if (!std::isfinite(inertia)) throw std::overflow_error("final SSE overflow");
    s.timing.final_assignment_ms=elapsed_ms(final,Clock::now());
    s.timing.compute_ms=elapsed_ms(start,Clock::now());
    result.inertia=inertia; result.threads_actual=s.actual; result.timing=s.timing;
    if (o.emit_solution) result.solution=KMeansSolution{std::move(s.labels),std::move(s.centers)};
    return result;
}
}
