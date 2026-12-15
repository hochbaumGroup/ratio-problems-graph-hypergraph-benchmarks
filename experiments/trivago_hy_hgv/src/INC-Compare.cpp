// Independent C++ reconstruction of HGV WWW'24 GLOBAL (not strongly-local)
// repeated mincut, using the ACTUAL Julia source network gadget from
// src/utils.jl DHSG_expansion_inc + ADHSG_flow_step_global.
// Uses Boost push-relabel (not authors' Julia HLPP); does not carry flow states
// between lambda iterations. Starts with optimal induced-seed density.
// Unweighted b_e=q_v=1 only; epsilon >= 0.
// Implemented and validated without executing original Julia code.
#include <boost/graph/adjacency_list.hpp>
#include <boost/graph/push_relabel_max_flow.hpp>
#include <vector>
#include <queue>
#include <iostream>
#include <iomanip>
#include <sstream>
#include <chrono>
#include <algorithm>
#include <cmath>
#include <numeric>
#include <fstream>
#include <stdexcept>
using namespace std;
using Clock=chrono::steady_clock;
using D=double;
using Traits=boost::adjacency_list_traits<boost::vecS,boost::vecS,boost::directedS>;
using Graph=boost::adjacency_list<boost::vecS,boost::vecS,boost::directedS,boost::no_property,
 boost::property<boost::edge_capacity_t,D,boost::property<boost::edge_residual_capacity_t,D,
 boost::property<boost::edge_reverse_t,Traits::edge_descriptor>>>>;
struct Network {
 Graph g;
 explicit Network(int n):g(n){}
 void arc(int u,int v,D c){
  auto cap=get(boost::edge_capacity,g);auto rev=get(boost::edge_reverse,g);
  auto [f,a]=boost::add_edge(u,v,g); auto [r,b]=boost::add_edge(v,u,g);
  cap[f]=c;cap[r]=0;rev[f]=r;rev[r]=f;
 }
};
struct H {int n,m,mode;D epsilon;vector<vector<int>>edges;vector<char>isR;vector<D> deg, frac,penalty;};
H read(){H h;int nnz;long long en,ed;
 if(!(cin>>h.n>>h.m>>nnz>>h.mode>>en>>ed)||h.n<1||h.m<1||nnz<0||ed<=0||en<0||(h.mode!=5&&h.mode!=6))throw runtime_error("bad header");
 h.epsilon=D(en)/ed;h.isR.resize(h.n);h.deg.assign(h.n,0);h.frac.assign(h.n,0);
 int nr=0;
 for(int i=0;i<h.n;i++){long long q;int r;if(!(cin>>q>>r)||q!=1||(r!=0&&r!=1))throw runtime_error("gadget baseline supports q=1 only");h.isR[i]=r;nr+=r;}
 if(!nr)throw runtime_error("R must be nonempty");h.edges.resize(h.m);long long got=0;
 for(auto &e:h.edges){long long b;int rank;if(!(cin>>b>>rank)||b!=1||rank<2||rank>h.n)throw runtime_error("gadget baseline supports b=1 and rank>=2 only");
  e.resize(rank);for(auto &v:e){if(!(cin>>v)||v<1||v>h.n)throw runtime_error("bad incidence vertex");--v;++got;h.deg[v]++;h.frac[v]+=1.0/rank;}
 }
 if(got!=nnz)throw runtime_error("wrong incidence total");h.penalty.resize(h.n);
 for(int i=0;i<h.n;i++)h.penalty[i]=h.isR[i]?0:h.epsilon*(h.mode==5?h.deg[i]/2:h.frac[i]);
 return h;
}
struct Result {vector<char> S;double build,cut;};
Result mincut(const vector<vector<int>>& E, int n, const vector<D>&p, D beta, bool hybrid, bool presaturate=true){
 auto tb=Clock::now();
 vector<D> frac(n,0), out2(n,0);
 int nodes=n;
 for(auto&e:E){for(int v:e)frac[v]+=1.0/e.size();if(e.size()>2)nodes++;if(e.size()==2)out2[min(e[0],e[1])]+=1.0;}
 int src=nodes,dst=nodes+1;
 Network nw(nodes+2);
 D inf=2.0*E.size()*n+1;
 int aux=n;
 for(auto&e:E){
  if(e.size()==2){
   int u=e[0],v=e[1];
   if(hybrid){if(u>v)swap(u,v);nw.arc(u,v,1.0);}
   else{nw.arc(u,v,0.5);nw.arc(v,u,0.5);}
  }else{
   int a=aux++;
   if(hybrid){nw.arc(src,a,1.0);for(int v:e)nw.arc(a,v,inf);}
   else{for(int v:e){nw.arc(v,a,1.0/e.size());nw.arc(a,v,inf);}}
  }
 }
 for(int v=0;v<n;v++){
  if(hybrid){D c=out2[v]-p[v]-beta;if(c>0)nw.arc(src,v,c);if(c<0)nw.arc(v,dst,-c);}
  else{D f=frac[v],q=p[v]+beta;
   if(q<0)throw runtime_error("negative sink terminal not supported");
   D common=presaturate?min(f,q):0;
   if(f-common>0)nw.arc(src,v,f-common);
   if(q-common>0)nw.arc(v,dst,q-common);}
 }
 auto built=Clock::now();
 boost::push_relabel_max_flow(nw.g,src,dst);
 auto solved=Clock::now();
 auto res=get(boost::edge_residual_capacity,nw.g);
 vector<char> seen(dst+1,0);queue<int>Q;Q.push(src);seen[src]=1;
 while(!Q.empty()){
  int u=Q.front();Q.pop();auto [b,e]=boost::out_edges(u,nw.g);
  for(;b!=e;++b){int v=boost::target(*b,nw.g);if(res[*b]>1e-9&&!seen[v]){seen[v]=1;Q.push(v);}}
 }
 seen.resize(n);
 return {seen,chrono::duration<double>(built-tb).count(),chrono::duration<double>(solved-built).count()};
}
D evaluate(const vector<vector<int>>&edges,const vector<D>& p,const vector<char>& s){
 double count=0,val=0;for(size_t i=0;i<s.size();i++)if(s[i]){count++;val-=p[i];}
 if(count==0)return -1e100;
 for(auto&e:edges){bool ok=true;for(int v:e)if(!s[v]){ok=false;break;}if(ok)val++;}
 return val/count;
}
struct DI {vector<char>S;D val;int iterations;double build,flow;};
DI solveDI(const vector<vector<int>>&edges,int n,const vector<D>&p,vector<char>init,int maxit,bool hybrid){
 D lam=max(0.0,evaluate(edges,p,init));
 int iters=0;double build=0,flow=0;
 for(int i=0;i<maxit;i++){
  auto r=mincut(edges,n,p,lam,hybrid);iters++;build+=r.build;flow+=r.cut;
  D gain=evaluate(edges,p,r.S);
  if(gain>lam+1e-9){lam=gain;init=move(r.S);}else break;
 }
 return {init,lam,iters,build,flow};
}
int main(int argc,char**argv){try{
 string dumpfile;bool hybrid=false;for(int i=1;i<argc;i++){if(string(argv[i])=="--dumpVertices" && i+1<argc)dumpfile=argv[++i];else if(string(argv[i])=="--network" && i+1<argc){string a=argv[++i];if(a=="hybrid")hybrid=true;else if(a=="gadget")hybrid=false;else throw runtime_error("invalid network");}else throw runtime_error("Usage: INC-COMPARISON --network hybrid|gadget [--dumpVertices path]");}
 auto t0=Clock::now();H h=read();
 // Exactly the Julia initialization pattern: solve unanchored DSP on induced H[R].
 vector<int>map(h.n,-1),back;
 for(int v=0;v<h.n;v++)if(h.isR[v]){map[v]=back.size();back.push_back(v);}
 vector<vector<int>> inE;
 for(auto &e:h.edges){bool yes=true;for(int v:e)if(!h.isR[v]){yes=false;break;}
  if(yes){vector<int>cur;for(int v:e)cur.push_back(map[v]);inE.push_back(move(cur));}
 }
 vector<char> allR(back.size(),1);vector<D> zero(back.size(),0);
 auto warm=solveDI(inE,(int)back.size(),zero,allR,(int)back.size()+2,hybrid);
 vector<char> init(h.n,0);
 for(size_t i=0;i<back.size();i++)if(warm.S[i])init[back[i]]=1;
 double seed_ratio=warm.val;
 auto run=solveDI(h.edges,h.n,h.penalty,init,h.n+2,hybrid);
 auto t1=Clock::now();
 if(!dumpfile.empty()){ofstream o(dumpfile);for(int v=0;v<h.n;v++)if(run.S[v])o<<v+1<<"\n";}
 cout<<setprecision(13)<<"NETWORK "<<(hybrid?"hybrid":"gadget")<<" RESULT "<<run.val<<" iterations="<<run.iterations
     <<" init_seed_density="<<seed_ratio<<" init_cuts="<<warm.iterations
     <<" build_s="<<run.build<<" flow_s="<<run.flow
     <<" total_s="<<chrono::duration<double>(t1-t0).count()
     <<" selected_vertices="<<count(run.S.begin(),run.S.end(),1)<<"\n";
}catch(exception&e){cerr<<"ERROR "<<e.what()<<"\n";return 2;}}
