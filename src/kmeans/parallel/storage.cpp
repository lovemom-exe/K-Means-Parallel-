#include "group89/parallel.hpp"
#include <fcntl.h>
#include <atomic>
#include <algorithm>
#include <cerrno>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>
#include <limits>
#include <cstring>
#include <cmath>
#include <fstream>
#include <stdexcept>

namespace group89 {
PointStorage map_u8bin(const std::string& path, std::size_t n, std::size_t d) {
    const int fd = open(path.c_str(), O_RDONLY);
    if (fd < 0) throw std::invalid_argument("cannot open u8bin");
    struct stat st{};
    if (fstat(fd, &st) || st.st_size < 8) {
        close(fd); throw std::invalid_argument("invalid u8bin size");
    }
    const auto bytes = static_cast<std::size_t>(st.st_size);
    void* mapping = mmap(nullptr, bytes, PROT_READ, MAP_PRIVATE, fd, 0);
    close(fd);
    if (mapping == MAP_FAILED) throw std::runtime_error("mmap failed");
    std::shared_ptr<void> owner(mapping, [bytes](void* p) { munmap(p, bytes); });
    const auto* data = static_cast<const std::uint8_t*>(mapping);
    auto le32 = [data](int offset) {
        std::uint32_t value = 0;
        for (int b = 0; b < 4; ++b) value |= std::uint32_t(data[offset+b]) << (8*b);
        return value;
    };
    const std::size_t rows = le32(0), dims = le32(4);
    if (!n || !d || !rows || !dims || dims != d || n > rows ||
        rows > (std::numeric_limits<std::size_t>::max()-8)/dims || bytes != 8+rows*dims)
        throw std::invalid_argument("u8bin header/payload/view mismatch");
    return {std::move(owner), data+8, n, d, rows, "u8", "aos"};
}
namespace {
bool read_full(int fd, std::uint8_t* out, std::size_t bytes, std::size_t offset) {
    while(bytes) {
        const auto got=pread(fd,out,std::min<std::size_t>(bytes,1U<<26),offset);
        if(got<0 && errno==EINTR) continue;
        if(got<=0) return false;
        offset+=got; out+=got; bytes-=got;
    }
    return true;
}
}
struct StreamFile {
    const int fd;
    const std::size_t width;
    const std::uint64_t id;
    inline static std::atomic<std::uint64_t> next{1};
    StreamFile(int file,std::size_t w):fd(file),width(w),id(next.fetch_add(1)) {}
    ~StreamFile() { close(fd); }
    StreamFile(const StreamFile&)=delete;
};

// No whole-file mapping. A thread keeps at most one 1024-row tile of this file.
// The serial ID prevents a stale hit if a subsequent input reuses an fd/address.
struct StreamTile {
    std::uint64_t id=0;
    std::size_t base=0;
    std::vector<std::uint8_t> buf;
    const std::uint8_t* get(const PointStorage& s,std::size_t& row) {
        const auto& file=*s.stream;
        constexpr std::size_t block=1024;
        const auto start=row/block*block;
        row-=start;
        if(id==file.id && base==start) return buf.data();
        id=0;
        const auto w=file.width, d=s.dimensions;
        const auto count=std::min(block,s.physical_rows-start);
        const auto span=s.layout=="aosoa" ? (count+31)/32*32 : count;
        try { buf.resize(span*d*w); } catch(...) { return nullptr; }
        if(s.layout=="soa") {
            for(std::size_t j=0;j<d;++j)
                if(!read_full(file.fd,buf.data()+j*count*w,count*w,(j*s.physical_rows+start)*w))
                    return nullptr;
        } else if(!read_full(file.fd,buf.data(),buf.size(),start*d*w)) return nullptr;
        base=start; id=file.id;
        return buf.data();
    }
};

double PointStorage::value(std::size_t i,std::size_t j) const {
    const auto width=dtype=="u8" ? 1 : dtype=="u16" || dtype=="f16" ? 2 : dtype=="f32" ? 4 : 8;
    const auto* data=u8;
    auto stride=physical_rows;
    if(stream) {
        thread_local StreamTile tile;
        data=tile.get(*this,i);
        // Never throw across an OpenMP region: non-finite checks reject failed I/O.
        if(!data) return std::numeric_limits<double>::quiet_NaN();
        stride=tile.buf.size()/dimensions/width;
    }
    const auto index=layout=="soa" ? j*stride+i :
        layout=="aosoa" ? (i/32)*dimensions*32+j*32+i%32 : i*dimensions+j;
    if(dtype=="u8") return data[index];
    std::uint64_t bits=0;
#if defined(__BYTE_ORDER__) && __BYTE_ORDER__ == __ORDER_LITTLE_ENDIAN__
    std::memcpy(&bits,data+index*width,width);
#else
    for(int b=0;b<width;++b) bits |= std::uint64_t(data[index*width+b])<<(8*b);
#endif
    if(dtype=="u16") return double(bits);
    if(dtype=="f16") {
        const int exponent=(bits>>10)&31, fraction=bits&1023;
        const double v=exponent==0 ? std::ldexp(double(fraction),-24) :
            exponent==31 ? (fraction ? std::numeric_limits<double>::quiet_NaN() : std::numeric_limits<double>::infinity()) :
            std::ldexp(double(1024+fraction),exponent-25);
        return bits&32768 ? -v : v;
    }
    if(dtype=="f32") {const auto b=static_cast<std::uint32_t>(bits);float v;std::memcpy(&v,&b,4);return v;}
    double v;std::memcpy(&v,&bits,8);return v;
}
PointStorage map_raw(const std::string& path,std::size_t n,std::size_t d,std::size_t rows,
                     const std::string& dtype,const std::string& layout,const std::string& backend) {
    if(!n || !d || rows<n || (layout!="aos" && layout!="soa" && layout!="aosoa") ||
       (dtype!="u8" && dtype!="u16" && dtype!="f16" && dtype!="f32" && dtype!="f64") ||
       (backend!="mmap" && backend!="memory" && backend!="stream")) throw std::invalid_argument("invalid raw storage options");
    const std::size_t width=dtype=="u8"?1 : dtype=="u16" || dtype=="f16"?2 : dtype=="f32"?4:8;
    const auto max=std::numeric_limits<std::size_t>::max();
    if(rows>max-31) throw std::invalid_argument("raw shape overflow");
    const auto padded=layout=="aosoa" ? (rows+31)/32*32 : rows;
    if(padded>max/width/d) throw std::invalid_argument("raw size overflow");
    const auto bytes=padded*d*width;
    const int fd=open(path.c_str(),O_RDONLY);
    if(fd<0) throw std::invalid_argument("cannot open raw storage");
    struct stat st{};
    if(fstat(fd,&st) || st.st_size<0 || static_cast<std::uint64_t>(st.st_size)!=bytes) {
        close(fd);throw std::invalid_argument("raw payload size mismatch");
    }
    // Own the descriptor before any buffer allocation can fail.
    struct Handle {int fd; ~Handle(){if(fd>=0) close(fd);}} handle{fd};
    PointStorage storage{};
    storage.rows=n; storage.dimensions=d; storage.physical_rows=rows;
    storage.dtype=dtype; storage.layout=layout;
    if(backend=="stream") {
        storage.stream=std::make_shared<StreamFile>(fd,width);
        handle.fd=-1;
    } else if(backend=="memory") {
        auto data=std::shared_ptr<std::uint8_t[]>(new std::uint8_t[bytes]);
        if(!read_full(fd,data.get(),bytes,0)) throw std::runtime_error("raw read failed");
        storage.u8=data.get(); storage.owner=std::shared_ptr<void>(data,data.get());
    } else {
        void* mapping=mmap(nullptr,bytes,PROT_READ,MAP_PRIVATE,fd,0);
        if(mapping==MAP_FAILED) throw std::runtime_error("raw mmap failed");
        storage.owner=std::shared_ptr<void>(mapping,[bytes](void* p){munmap(p,bytes);});
        storage.u8=static_cast<const std::uint8_t*>(mapping);
    }
    storage.contiguous_u8 = !storage.stream && dtype=="u8" && layout=="aos";
    // Finite input validation belongs to load, not the timed Lloyd loop.
    if(dtype!="u8" && dtype!="u16")
        for(std::size_t i=0;i<n;++i) for(std::size_t j=0;j<d;++j)
            if(!std::isfinite(storage.value(i,j))) throw std::invalid_argument("nonfinite raw input");
    return storage;
}

}
