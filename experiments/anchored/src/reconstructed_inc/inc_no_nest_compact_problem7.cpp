// Independently implemented simulation of Huang et al.'s density-improvement
// framework for Problem 7, extended to signed node rewards and positive q_i.
// Not the authors' Julia implementation. Boost push_relabel_max_flow is called
// afresh for EACH tested density, with no continuation, no contraction.
// Uses symmetric (COMPACT) mincut formulation, integer exact ratio updates.
// License for this benchmark driver: CC0 1.0 public domain.
#include <boost/graph/adjacency_list.hpp>
#include <boost/graph/push_relabel_max_flow.hpp>
#include <algorithm>
#include <cassert>
#include <chrono>
#include <cinttypes>
#include <cstdint>
#include <cstdlib>
#include <deque>
#include <iomanip>
#include <iostream>
#include <limits>
#include <numeric>
#include <stdexcept>
#include <tuple>
#include <vector>
using namespace std;
using ll=long long;
struct Edge {int u,v; ll w;};
struct Problem {int n; vector<ll>q,r,d; vector<Edge>edges;};
using Traits=boost::adjacency_list_traits<boost::vecS,boost::vecS,boost::directedS>;
using Graph=boost::adjacency_list<boost::vecS,boost::vecS,boost::directedS,
    boost::no_property,
    boost::property<boost::edge_capacity_t,ll,
      boost::property<boost::edge_residual_capacity_t,ll,
        boost::property<boost::edge_reverse_t,Traits::edge_descriptor>>>>;
struct FlowGraph {Graph g; explicit FlowGraph(int n):g(n){}
 void addArc(int i,int j,ll c) {if(c<0)throw runtime_error("negative capacity");
   auto cap=get(boost::edge_capacity,g); auto rev=get(boost::edge_reverse,g);
   auto [a,ok]=boost::add_edge(i,j,g); auto [b,ok2]=boost::add_edge(j,i,g);
   cap[a]=c;cap[b]=0; rev[a]=b;rev[b]=a;
 }
};
static ll narrow(__int128 x){if(x<0 || x>numeric_limits<ll>::max()/8)throw runtime_error("integer capacity overflow");return (ll)x;}
static Problem read_problem(){int n,m; if(!(cin>>n>>m) || n<=0 || m<0)throw runtime_error("invalid n m");
 Problem p{n,vector<ll>(n),vector<ll>(n),vector<ll>(n),{}}; p.edges.reserve(m);
 for(int i=0;i<n;i++){if(!(cin>>p.q[i]>>p.r[i])||p.q[i]<=0)throw runtime_error("invalid node data");}
 for(int k=0;k<m;k++){int u,v;ll w; if(!(cin>>u>>v>>w)||u<1||v>n||u>=v||w<=0)throw runtime_error("invalid edge data");
 --u;--v;p.edges.push_back({u,v,w});p.d[u]+=w;p.d[v]+=w;}
 return p;
}
static pair<ll,ll> compute_ratio(const Problem& p,const vector<unsigned char>& isS){__int128 n=0,d=0;
 for(int i=0;i<p.n;i++) if(isS[i]){n+=p.r[i];d+=p.q[i];}
 for(auto&e:p.edges)if(isS[e.u]&&isS[e.v])n+=e.w;
 if(d==0) return {0,0}; if(n< numeric_limits<ll>::min()||n>numeric_limits<ll>::max()||d>numeric_limits<ll>::max())throw runtime_error("ratio overflow");
 ll nn=(ll)n,dd=(ll)d,g=std::gcd(nn,dd);return {nn/g,dd/g};
}
struct Cut {vector<unsigned char> inS; double build_seconds,flow_seconds;};
static Cut cutAt(const Problem &p,ll num,ll den){
 const auto begin=chrono::steady_clock::now();
 FlowGraph fg(p.n+2);int s=p.n,t=p.n+1;
 // Compact symmetric graph: bidirected edge arcs of w*den, and
 // terminal capacities based on d_i*den+2*r_i*den-2*num*q_i.
 // This is exactly 2*den times the compact network for beta=num/den.
 for(auto&e:p.edges){ll cap=narrow((__int128)e.w*den);fg.addArc(e.u,e.v,cap);fg.addArc(e.v,e.u,cap);}
 for(int i=0;i<p.n;i++){
 __int128 wi=((__int128)p.d[i]+2*(__int128)p.r[i])*den-2*(__int128)num*p.q[i];
 if(wi>=0){fg.addArc(s,i,narrow(wi));fg.addArc(i,t,0);}
 else {fg.addArc(s,i,0);fg.addArc(i,t,narrow(-wi));}
 }
 const auto start=chrono::steady_clock::now();
 boost::push_relabel_max_flow(fg.g,s,t);
 const auto end=chrono::steady_clock::now();
 auto res=get(boost::edge_residual_capacity,fg.g);
 vector<unsigned char>seen(p.n+2,0);deque<int>queue;seen[s]=1;queue.push_back(s);
 while(!queue.empty()){int v=queue.front();queue.pop_front();
 auto [ei,ej]=boost::out_edges(v,fg.g);
 for(;ei!=ej;++ei){auto e=*ei;int x=boost::target(e,fg.g);
 if(res[e]>0&&!seen[x]){seen[x]=1;queue.push_back(x);}}
 }
 seen.resize(p.n);
 return {move(seen), chrono::duration<double>(start-begin).count(),chrono::duration<double>(end-start).count()};
}
int main(int argc,char**argv){
 try{
 bool trace=false;for(int i=1;i<argc;i++)if(string(argv[i])=="--trace")trace=true;
 const auto wallBegin=chrono::steady_clock::now();auto p=read_problem();
 vector<unsigned char>S(p.n,1);auto [num,den]=compute_ratio(p,S);
 if(trace)cout<<"BREAKPOINT 0 "<<setprecision(15)<<(double)num/den<<"\n";
 double build=0,flow=0; int iterations=0;
 for(int it=1;it<=p.n+2;it++){
 Cut cut=cutAt(p,num,den);build+=cut.build_seconds;flow+=cut.flow_seconds;iterations++;
 auto [n2,d2]=compute_ratio(p,cut.inS);
 __int128 improvement=(__int128)n2*den-(__int128)num*d2;
 if(d2!=0 && improvement>0){num=n2;den=d2;S=move(cut.inS);if(trace)cout<<"BREAKPOINT "<<it<<" "<<setprecision(15)<<(double)num/den<<"\n";}
 else break;
 if(it==p.n+2)throw runtime_error("did not converge");
 }
 double secs=chrono::duration<double>(chrono::steady_clock::now()-wallBegin).count();
 ll setSize=accumulate(S.begin(),S.end(),0LL);
 cout<<setprecision(15)<<"RESULT "<<(double)num/den<<" iterations="<<iterations
   <<" size="<<setSize<<" build_s="<<build<<" flow_s="<<flow<<" total_s="<<secs<<"\n";
 return 0;
 }catch(const exception&e){cerr<<"ERROR "<<e.what()<<"\n";return 2;}
}
