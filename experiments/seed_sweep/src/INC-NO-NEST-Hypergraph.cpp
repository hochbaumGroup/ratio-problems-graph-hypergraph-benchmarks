// Independent C++ implementation of density improvement for hypergraph ADSH/
// ADSH-F, following the repeated min-cut structure of Huang et al. (WWW 2024).
// It uses Boost push-relabel; does NOT implement authors' Julia local algorithm.
// It does NOT use parametric continuation nor nestedness/contraction.
// License for this independent benchmarking driver: CC0 1.0.
#include <boost/graph/adjacency_list.hpp>
#include <boost/graph/push_relabel_max_flow.hpp>
#include <vector>
#include <queue>
#include <iostream>
#include <string>
#include <chrono>
#include <numeric>
#include <stdexcept>
#include <iomanip>
#include <climits>
using namespace std;
using ll=long long;
static ll gcdll(ll a,ll b){while(b){ll z=a%b;a=b;b=z;}return a;}
static ll lcmSafe(ll a,ll b){__int128 k=(__int128)a/gcdll(a,b)*b;if(k>1000000)throw runtime_error("LCM scale too large");return (ll)k;}
static ll cast128(__int128 v){if(v<0||v>LLONG_MAX/8)throw runtime_error("overflow: 64-bit bound");return (ll)v;}
struct Hyper {ll benefit;vector<int>vertices;};
struct Instance {int n,m,mode;ll epsN,epsD,scale;vector<ll>q,p;vector<int>seed;vector<Hyper> edges;};
static Instance readInstance(){Instance h;
 int l;
 if(!(cin>>h.n>>h.m>>l>>h.mode>>h.epsN>>h.epsD)||h.n<=0||h.m<=0||l<0||
   (h.mode!=5&&h.mode!=6)||h.epsN<0||h.epsD<=0)throw runtime_error("bad instance header");
 h.q.resize(h.n);h.p.assign(h.n,0);h.seed.resize(h.n);h.scale=2*h.epsD;
 int rcount=0;
 for(int i=0;i<h.n;i++){
  if(!(cin>>h.q[i]>>h.seed[i])||h.q[i]<=0||(h.seed[i]!=0&&h.seed[i]!=1))throw runtime_error("bad vertex");
  rcount+=h.seed[i];
 }
 if(!rcount)throw runtime_error("seed set must be nonempty");
 h.edges.resize(h.m);int incid=0;
 for(int e=0;e<h.m;e++){
  int rank; ll b;if(!(cin>>b>>rank)||b<=0||rank<=0||rank>h.n)throw runtime_error("bad edge");
  h.edges[e].benefit=b;h.edges[e].vertices.resize(rank);
  if(h.mode==6)h.scale=lcmSafe(h.scale,rank*h.epsD);
  for(int &v:h.edges[e].vertices){if(!(cin>>v)||v<1||v>h.n)throw runtime_error("bad incidence");v--;incid++;}
 }
 if(incid!=l)throw runtime_error("incidence count mismatch");
 for(auto &e:h.edges){
  e.benefit*=h.scale;
  for(auto v:e.vertices)if(!h.seed[v]){
   if(h.mode==5) h.p[v]+=h.epsN*(h.scale/(2*h.epsD));
   else h.p[v]+=h.epsN*(h.scale/(h.epsD*(ll)e.vertices.size()));
  }
 }
 return h;
}
using Traits=boost::adjacency_list_traits<boost::vecS,boost::vecS,boost::directedS>;
using Graph=boost::adjacency_list<boost::vecS,boost::vecS,boost::directedS, boost::no_property,
  boost::property<boost::edge_capacity_t,ll,boost::property<boost::edge_residual_capacity_t,ll,
   boost::property<boost::edge_reverse_t,Traits::edge_descriptor>>>>;
struct CutGraph{Graph g;explicit CutGraph(int n):g(n){};
 void add(int u,int v,ll c){
  if(c<0)throw runtime_error("negative capacity");
  auto cap=get(boost::edge_capacity,g);auto rev=get(boost::edge_reverse,g);
  auto [a,ok]=boost::add_edge(u,v,g);auto [b,ok2]=boost::add_edge(v,u,g);
  cap[a]=c;cap[b]=0;rev[a]=b;rev[b]=a;
 }
};
using Clock=chrono::steady_clock;
static double seconds(Clock::time_point a,Clock::time_point b){return chrono::duration<double>(b-a).count();}
struct Ratio{ll num,den;};
static Ratio eval(const Instance&h,const vector<char>& chosen){
  __int128 a=0,b=0;
  for(int v=0;v<h.n;v++)if(chosen[v]){a-=h.p[v];b+=h.q[v];}
  for(auto &e:h.edges){bool all=true;for(auto v:e.vertices)if(!chosen[v]){all=false;break;}
    if(all)a+=e.benefit;
  }
  if(b==0)return {0,0};
  if(a<LLONG_MIN||a>LLONG_MAX||b>LLONG_MAX)throw runtime_error("ratio overflow");
  ll num=(ll)a,den=(ll)b,g=gcdll(num>=0?num:-num,den);
  return {num/g,den/g};
}
struct Cut{vector<char>chosen;double build_s,solve_s;};
static Cut solve(const Instance& h,Ratio lambda){
 const auto begin=Clock::now();
 const int s=h.n+h.m,t=s+1;
 CutGraph cg(t+1);
 __int128 sumB=0;for(auto &e:h.edges)sumB+=e.benefit;
 // Every capacity is scaled by lambda.den.  The finite 'infinity' here
 // exceeds the all-hyperedges-rejected cut capacity (sumB*den).
 ll big=cast128(sumB*lambda.den+1);
 for(int e=0;e<h.m;e++){
  int node=h.n+e;
  cg.add(s,node,cast128((__int128)h.edges[e].benefit*lambda.den));
  for(auto v:h.edges[e].vertices)cg.add(node,v,big);
 }
 for(int v=0;v<h.n;v++){
  __int128 cap=(__int128)h.p[v]*lambda.den+(__int128)lambda.num*h.q[v];
  cg.add(v,t,cast128(cap));
 }
 const auto built=Clock::now();
 boost::push_relabel_max_flow(cg.g,s,t);
 const auto solved=Clock::now();
 auto res=get(boost::edge_residual_capacity,cg.g);
 vector<char>seen(t+1,0);queue<int>q;seen[s]=1;q.push(s);
 while(!q.empty()){
  int u=q.front();q.pop();
  auto [it,end]=boost::out_edges(u,cg.g);
  for(;it!=end;++it){auto a=*it;int v=boost::target(a,cg.g);
    if(res[a]>0&&!seen[v]){seen[v]=1;q.push(v);}
  }
 }
 seen.resize(h.n);
 return {seen,seconds(begin,built),seconds(built,solved)};
}
int main(int argc,char**argv){try{
 bool trace=false;for(int i=1;i<argc;i++)if(string(argv[i])=="--trace")trace=true;
 const auto t0=Clock::now();
 const auto h=readInstance();
 vector<char>S(h.n,0);for(int v=0;v<h.n;v++)S[v]=h.seed[v];
 Ratio lam=eval(h,S);
 if(lam.den<=0||lam.num<0)throw runtime_error("bad lower bound");
 if(trace)cout<<"BREAKPOINT 0 "<<setprecision(15)<<(double)lam.num/lam.den/h.scale<<"\n";
 int iters=0;double build=0,flow=0;
 for(int k=1;k<=h.n+2;k++){
  auto cut=solve(h,lam);build+=cut.build_s;flow+=cut.solve_s;iters++;
  Ratio next=eval(h,cut.chosen);
  __int128 improve=next.den ? (__int128)next.num*lam.den-(__int128)lam.num*next.den : 0;
  if(next.den>0&&improve>0){lam=next;S=move(cut.chosen);
    if(trace)cout<<"BREAKPOINT "<<k<<" "<<setprecision(15)<<(double)lam.num/lam.den/h.scale<<"\n";
  }else break;
  if(k==h.n+2)throw runtime_error("iteration count unexpectedly exceeded n");
 }
 const auto t1=Clock::now();
 long long selected=0;for(char x:S)selected+=x;
 cout<<setprecision(15)<<"RESULT "<<(double)lam.num/lam.den/h.scale
   <<" iterations="<<iters<<" selected_vertices="<<selected
   <<" build_s="<<build<<" flow_s="<<flow<<" total_s="<<seconds(t0,t1)<<"\n";
 return 0;
 }catch(exception&e){cerr<<"ERROR "<<e.what()<<"\n";return 2;}}
