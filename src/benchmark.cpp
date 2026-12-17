#include <algorithm>
#include <chrono>
#include <fstream>
#include <iostream>
#include <iterator>
#include <stdexcept>
#include <string>
#include <vector>
#include <filesystem>
#include <random>
#include <zlib.h>
extern "C" int BZ2_bzBuffToBuffCompress(char*,unsigned int*,char*,unsigned int,int,int,int);
extern "C" int BZ2_bzBuffToBuffDecompress(char*,unsigned int*,char*,unsigned int,int,int);
using Bytes=std::vector<unsigned char>;
using Clock=std::chrono::steady_clock;
Bytes encode(const Bytes& x,int a){
 if(a==0){Bytes y; y.reserve(2*x.size());for(size_t i=0;i<x.size();){size_t j=i+1;while(j<x.size()&&x[j]==x[i]&&j-i<255)++j;y.push_back(j-i);y.push_back(x[i]);i=j;}return y;}
 if(a==1){uLongf n=compressBound(x.size());Bytes y(n);if(compress2(y.data(),&n,x.data(),x.size(),6)!=Z_OK)throw std::runtime_error("zlib");y.resize(n);return y;}
 unsigned n=x.size()+x.size()/100+601;Bytes y(n);if(BZ2_bzBuffToBuffCompress((char*)y.data(),&n,(char*)x.data(),x.size(),6,0,30)!=0)throw std::runtime_error("bzip2");y.resize(n);return y;
}
Bytes decode(const Bytes& y,int a,size_t size){
 if(a==0){if(y.size()%2)throw std::runtime_error("bad RLE");Bytes x;for(size_t i=0;i<y.size();i+=2)x.insert(x.end(),y[i],y[i+1]);return x;}
 Bytes x(size);if(a==1){uLongf n=size;if(uncompress(x.data(),&n,y.data(),y.size())!=Z_OK||n!=size)throw std::runtime_error("zlib decode");}
 else{unsigned n=size;if(BZ2_bzBuffToBuffDecompress((char*)x.data(),&n,(char*)y.data(),y.size(),0,0)!=0||n!=size)throw std::runtime_error("bzip2 decode");}return x;
}
int main(int argc,char**argv){
 if(argc!=2){std::cerr<<"usage: benchmark corpus_dir\n";return 1;}
 std::vector<std::filesystem::path> paths;for(auto&f:std::filesystem::directory_iterator(argv[1]))if(f.path().extension()==".txt")paths.push_back(f.path());std::sort(paths.begin(),paths.end());
 std::mt19937 gen(2026);const char*names[]={"RLE","DEFLATE","BZIP2"};
 for(Bytes x: {Bytes{0},Bytes{255,0,255},Bytes(600,7),Bytes{0xd8,0xa7,0xd9,0x84}})for(int a=0;a<3;a++)if(decode(encode(x,a),a,x.size())!=x)throw std::runtime_error("unit test failed");
 std::cout<<"instance,algorithm,trial,input_bytes,output_bytes,compress_us,decompress_us\n";
 for(auto&p:paths){std::ifstream f(p,std::ios::binary);Bytes x((std::istreambuf_iterator<char>(f)),{});if(x.empty())continue;
 for(int a=0;a<3;a++)if(decode(encode(x,a),a,x.size())!=x)throw std::runtime_error("round trip failed");
 for(int trial=0;trial<7;trial++){std::vector<int> order{0,1,2};std::shuffle(order.begin(),order.end(),gen);for(auto a:order){
 auto begin=Clock::now();auto y=encode(x,a);auto mid=Clock::now();auto z=decode(y,a,x.size());auto end=Clock::now();if(z!=x)throw std::runtime_error("round trip");
 auto us=[](auto d){return std::chrono::duration<double,std::micro>(d).count();};
 std::cout<<p.stem().string()<<","<<names[a]<<","<<trial+1<<","<<x.size()<<","<<y.size()<<","<<us(mid-begin)<<","<<us(end-mid)<<"\n";
 }}
 }
}
