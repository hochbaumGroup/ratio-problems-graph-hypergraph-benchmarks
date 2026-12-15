#include <stdio.h>
#include <math.h>
#include <sys/time.h>
#include <sys/resource.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>

typedef long long int llint;

int readInt()
{
  int res = 0;
  int sign = 1;
  char c = getchar_unlocked();
  while( c < '0' || c > '9' )
  {
    if (c == '-')
    {
      sign = -1;
    }
    c = getchar_unlocked();
  }

  while ( c >= '0' )
  {
    res = res*10 + (c - '0');
    c = getchar_unlocked();
  }
  return sign*res;
}

static char *
getNextWord (char *line, char *word)
{
  int wordlength = 0;

  while (((*line) == ' ') || ((*line) == '\t') || ((*line) == '\n') || ((*line) == '\0'))
  {
    ++ line;
  }

  while (((*line) != ' ') && ((*line) != '\t') && ((*line) != '\n') && ((*line) != '\0'))
  {
    word[wordlength] = (*line);
    ++ wordlength;
    ++ line; 
  }
  
  word[wordlength] = '\0';
  return line;
}

double
fmax(double a, double b)
{
  return (a>b) ? a : b;
}

double
fmin(double a, double b)
{
  return (a<b) ? a : b;
}

int 
max(int a, int b)
{
  return (a>b) ? a : b;
}

int 
min(int a, int b)
{
  return (a<b) ? a : b;
}


long long 
lmax(long long a, long long b)
{
  return (a>b) ? a : b;
}

long long 
lmin(long long a, long long b)
{
  return (a<b) ? a : b;
}

long long
ceil_div(long long a, long long b)
{
  // b > 0; C division truncates toward zero, so adjust for negative a
  return (a >= 0) ? a/b + (a%b != 0) : -((-a)/b);

}

long long
floor_div(long long a, long long b)
{
  // b > 0
  return (a >= 0) ? a/b : -((-a+b-1)/b);
}

static double 
timer (void)
{
  struct rusage r;

  getrusage(0, &r);
  return (double) (r.ru_utime.tv_sec + r.ru_utime.tv_usec / (double)1000000);
}

struct node;

typedef struct arc 
{
  long long flow;
  long long  capacity;
  long long intercept;
  long long slope;
  int from;
  int to;
  char direction;
} Arc;

typedef struct node 
{
  struct node *parent;
  struct node *childList;
  struct node *nextScan;
  struct node *next;
  struct node *prev;
  Arc **outOfTree;
  Arc *arcToParent;
  long long excess;
  int numOutOfTree;
  int nextArc;
  int visited;
  int numAdjacent;
  int label;
  int breakpoint;
} Node;


typedef struct root 
{
  Node *start;
  Node *end;
} Root;

// edge of the original graph
typedef struct edge
{
  int u;
  int v;
  int w;
} Edge;

//---------------  Global variables ------------------
static long long APP_VAL = 10000LL;
static int DECIMALS = 4;
static int n = 0;
static int m = 0;
static int numNodes = 0;
static int numArcs = 0;
static int source = 0;
static int sink = 0;
static int numParams = 0;
static int lastInternalArc = 0;
static int weightedEdges = 0;
static int weightedNodes = 0;
static int valuedNodes = 0;
static int nLeft = 0; // hyperedges
static int *seedFlag=NULL, *hyperSize=NULL, *incOffset=NULL, *incVertex=NULL;
static long long *benefit=NULL, *penalty=NULL, *denom=NULL;
static long long benefitScale=1, totalPenalty=0, totalQ=0, seedBenefit=0, seedQ=0;
static long long epsNumer=0, epsDenom=1;
static int hyperMode=5, incidenceCount=0;
static long long rawTotalBenefit=0;
static long double *fracPenaltyAccumulator=NULL;

static int nPair=0, *pairU=NULL, *pairV=NULL;
static long long *pairBenefit=NULL, *d2Out=NULL;
static int numPositiveTerminal=0;

static long long lcm_safe(long long a,long long b) {
  long long x=a,y=b; while(y){ long long t=x%y;x=y;y=t; }
  __int128 z=(__int128)a/x*b;
  if(z>1000000000000LL) { fprintf(stderr,"LCM scale exceeds extended 1e12 bound. Restrict hyperedge sizes or use larger-integer capacities.\n"); exit(2); }
  return (long long)z;
}

static int nRight = 0;
static int *hnsnEdgeU = NULL;
static int *hnsnEdgeV = NULL;
static long long totalLeftWeight = 0;
static long long totalRightCost = 0;
static int autoExact = 0;
static int exactCertified = 0;
static char *dumpFileName = NULL;
static char *dumpNeighborhoodFileName = NULL;

static double initTime = 0.0f;
static double injectedLambda = 0.0f;
static int hasInjectedLambda = 0;
 
long long currLambda = 0;

static int highestStrongLabel = 1;

static Node *adjacencyList = NULL;
static Root *strongRoots = NULL;
static int *labelCount = NULL;
static Arc *arcList = NULL;
static Edge *edges = NULL;

static double TOL = 1e-5;
static double totDegreeSourceSet = 0.0;
static double totWeightSourceSet = 0.0;

static int *degrees = NULL;
static int *adjacents = NULL;
static int *values = NULL;
static int *weights = NULL;
static char *inSourceSet = NULL;
static char *bestSourceSet = NULL;
static int *edgeEnd = NULL;
static int *firstEdge = NULL;

static FILE *dumpSourceSetFile = NULL;
//-----------------------------------------------------

#ifdef STATS
static llint numPushes = 0;
static int numMergers = 0;
static int numRelabels = 0;
static int numGaps = 0;
static llint numArcScans = 0;
#endif



// Original-network source sets: 0..m-1 are hyperedges, m..m+n-1 vertices.
// Benefit and penalty use an integer common scale to preserve fractional-volume degrees.
static long long computeNumerator(char *chosen)
{
  __int128 z=0;
  for (int e=0;e<nLeft;e++) if(chosen[e]) z+=benefit[e];
  for (int e=0;e<nPair;e++) if(chosen[nLeft+pairU[e]]&&chosen[nLeft+pairV[e]]) z+=pairBenefit[e];
  for (int v=0;v<nRight;v++) if(chosen[nLeft+v]) z-=penalty[v];
  z*=APP_VAL;
  if(z>LLONG_MAX || z<LLONG_MIN) {fprintf(stderr,"Numerator overflow.\n");exit(5);}
  return (long long)z;
}
static long long computeSourceWeight(char *chosen)
{
  long long z=0;
  for(int v=0;v<nRight;v++) if(chosen[nLeft+v]) z+=denom[v];
  return z;
}
static long long evalTrueNumerator(char *chosen)
{
  long long ans=0;
  for(int v=0;v<nRight;v++) if(chosen[nLeft+v]) ans-=penalty[v];
  for(int e=0;e<nPair;e++)
    if(chosen[nLeft+pairU[e]]&&chosen[nLeft+pairV[e]])ans+=pairBenefit[e];
  for(int e=0;e<nLeft;e++) {
    int all=1;
    for(int j=incOffset[e];j<incOffset[e+1];j++)
      if(!chosen[nLeft+incVertex[j]]){all=0;break;}
    if(all) ans+=benefit[e];
  }
  return ans;
}
static int dumpSelectedSet(FILE *out,const char*chosen,int left)
{
  int count=0,off=left?0:nLeft,lim=left?nLeft:nRight;
  for(int i=0;i<lim;i++)if(chosen[off+i]){fprintf(out,"%d\n",i+1);count++;}
  return count;
}
static void
copySourceSet(void)
{
  int i;
  for( i=0; i<numNodes-2; i++ )
  {
    bestSourceSet[i] = inSourceSet[i];
  }
}

static long long checkedMultiply(long long a, long long b, const char *what)
{
  __int128 result=(__int128)a*b;
  if (result>LLONG_MAX || result<LLONG_MIN)
  {
    fprintf(stderr,"64-bit overflow in %s; reduce --accuracy or input weights.\n",what);
    exit(5);
  }
  return (long long)result;
}

static long long 
computeArcCapacity(const Arc *ac, long long param)
{
  if( ac->to == sink )
  {
 
    return lmax( ac->intercept- checkedMultiply(param,ac->slope,"sink capacity"), 0);
  }
  else if( ac->from == source )
  {
    return lmax( checkedMultiply(param,ac->slope,"source capacity") - ac->intercept, 0);
  }
  return ac->intercept;
}

static void
initializeNode (Node *nd, const int n)
{
  nd->label = 0;
  nd->excess = 0;
  nd->parent = NULL;
  nd->childList = NULL;
  nd->nextScan = NULL;
  nd->nextArc = 0;
  nd->numOutOfTree = 0;
  nd->arcToParent = NULL;
  nd->next = NULL;
  nd->prev = NULL;
  nd->visited = 0;
  nd->numAdjacent = 0;
  nd->outOfTree = NULL;
  nd->breakpoint = (numParams+1);
}

static void
initializeRoot (Root *rt) 
{
  rt->start = (Node *) malloc (sizeof(Node));
  rt->end = (Node *) malloc (sizeof(Node));

  if ((rt->start == NULL) || (rt->end == NULL))
  {
    printf ("%s Line %d: Out of memory\n", __FILE__, __LINE__);
    exit (1);
  }

  initializeNode (rt->start, 0);
  initializeNode (rt->end, 0);

  rt->start->next = rt->end;
  rt->end->prev = rt->start;
}


static void
freeRoot (Root *rt) 
{
  free(rt->start);
  rt->start = NULL;

  free(rt->end);
  rt->end = NULL;
}

static void
liftAll (Node *rootNode, const int theparam) 
{
  Node *temp, *current=rootNode;

  current->nextScan = current->childList;

  -- labelCount[current->label];
  current->label = numNodes;  
  current->breakpoint = (theparam+1);


  inSourceSet[(int)(current-adjacencyList) - 2] = 0;

  for ( ; (current); current = current->parent)
  {
    while (current->nextScan) 
    {
      temp = current->nextScan;
      current->nextScan = current->nextScan->next;
      current = temp;
      current->nextScan = current->childList;

      inSourceSet[(int)(current-adjacencyList) - 2] = 0;
      -- labelCount[current->label];
      current->label = numNodes;
      current->breakpoint = (theparam+1); 
    }
  }
}

static void
addToStrongBucket (Node *newRoot, Node *rootEnd) 
{
  newRoot->next = rootEnd;
  newRoot->prev = rootEnd->prev;
  rootEnd->prev = newRoot;
  newRoot->prev->next = newRoot;
}

static void
createOutOfTree (Node *nd)
{
  if (nd->numAdjacent)
  {
    if ((nd->outOfTree = (Arc **) malloc (nd->numAdjacent * sizeof (Arc *))) == NULL)
    {
      printf ("%s Line %d: Out of memory\n", __FILE__, __LINE__);
      exit (1);
    }
  }
}

static void
initializeArc (Arc *ac)
{
  int i;

  ac->from = 0;
  ac->to = 0;
  ac->capacity = 0;
  ac->flow = 0;
  ac->direction = 1;
  ac->intercept = 0;
  ac->slope = 0;
  //ac->capacities = NULL;
}

static void
addOutOfTreeNode (Node *n, Arc *out) 
{
  n->outOfTree[n->numOutOfTree] = out;
  ++ n->numOutOfTree;
}



int
cmp_deg(const void *lhs,const void *rhs)
{
  int a = *((int*)lhs);
  int b = *((int*)rhs);

  return (firstEdge[b+1]-firstEdge[b]) - (firstEdge[a+1]-firstEdge[a]);

}

int cmp_edge(const void *lhs, const void *rhs)
{
  Edge *el = (Edge *)lhs;
  Edge *er = (Edge *)rhs;

  if(el->u < er->u) return -1;
  if(el->u > er->u) return 1;

  if(el->v < er->v) return -1;
  if(el->v > er->v) return 1;

}

#ifdef USE_HEURISTIC
static long long 
computeHeuristicLambda()
{

  long long numerator = 0;
  long long denominator = 0;
  
  int i;
  int u;
  int v;
  int e;

  int *order = NULL;
  long long bestLambda = 0;
  if ((order= (int*) malloc ((numNodes-2) * sizeof (int))) == NULL)
  {
    printf ("%s, %d: could not allocate memory.\n", __FILE__, __LINE__);
    exit (1);
  } 

  for( i=0; i<numNodes-2; i++)
  {
    inSourceSet[u] = 0;
    order[i]=i;
  }

  qsort(order, numNodes-2, sizeof(int), cmp_deg);

  for( i=0; i<(numNodes-2); ++i)
  {
    u = order[i];

    if(inSourceSet[u]) continue;
    inSourceSet[u] = 1;

    denominator += weights[u];
    numerator += values[u]*APP_VAL;


    for( e = firstEdge[u]; edges[e].u==u ; ++e)

    {

      v = edges[e].v;//edgeEnd[e];
      if( !inSourceSet[v] ) continue;

      numerator += edges[e].w*APP_VAL; 

    }


    long long thisLambda = ceil_div(numerator,denominator);

    bestLambda = lmax(thisLambda, bestLambda);

  }
  free(order);

  return bestLambda;
  
}
#endif

// Input format: n_vertices m_hyperedges incidence_total mode eps_num eps_den
// then n lines: q_v seed(0/1), and m lines: benefit_e rank_e v1 ... vrank.
// Mode 5: d_v=#incident hyperedges; penalty = eps*d_v/2.
// Mode 6: d_v^frac=sum_(e contains v) 1/|e|; penalty=eps*d_v^frac.
// Denominator q_v>0; seed set must be nonempty.
// Reverse every arc of the user's bipartite cut network so parametric source
// capacities grow, as required by the existing IPC/HPF continuation core.
static void readGraphFile(void)
{
  int nV,mE,L;
  if(scanf("%d %d %d %d %lld %lld",&nV,&mE,&L,&hyperMode,&epsNumer,&epsDenom)!=6 ||
     nV<1 || mE<0 || L<0 || (hyperMode!=5 && hyperMode!=6) || epsNumer<0 || epsDenom<=0)
  {fprintf(stderr,"Invalid header.\n");exit(2);}
  nRight=nV;
  seedFlag=calloc((size_t)nRight,sizeof(int));
  penalty=calloc((size_t)nRight,sizeof(long long));
  denom=calloc((size_t)nRight,sizeof(long long));
  d2Out=calloc((size_t)nRight,sizeof(long long));
  hyperSize=malloc((size_t)(mE+1)*sizeof(int));
  incOffset=malloc((size_t)(mE+1)*sizeof(int));
  incVertex=malloc((size_t)(L+1)*sizeof(int));
  benefit=calloc((size_t)mE+1,sizeof(long long));
  pairU=malloc((size_t)(mE+1)*sizeof(int));
  pairV=malloc((size_t)(mE+1)*sizeof(int));
  pairBenefit=malloc((size_t)(mE+1)*sizeof(long long));
  if(!seedFlag||!penalty||!denom||!d2Out||!hyperSize||!incOffset||!incVertex||!benefit||!pairU||!pairV||!pairBenefit)
   {fprintf(stderr,"Allocation failed.\n");exit(2);}
  int numSeeds=0;
  for(int i=0;i<nRight;i++){
    int qi,sd;
    if(scanf("%d %d",&qi,&sd)!=2 || qi<=0 || (sd!=0&&sd!=1))
      {fprintf(stderr,"Bad vertex specification.\n");exit(2);}
    seedFlag[i]=sd;denom[i]=qi;totalQ+=qi;numSeeds+=sd;
    if(sd)seedQ+=qi;
  }
  if(!numSeeds){fprintf(stderr,"Nonempty seed set needed.\n");exit(2);}
  benefitScale=(hyperMode==6)?1000000LL:2*epsDenom;
  fracPenaltyAccumulator=calloc((size_t)nRight,sizeof(long double));
  if(!fracPenaltyAccumulator){fprintf(stderr,"Failed allocate fractional accumulators.\n");exit(2);}
  if(benefitScale>1000000000000LL){fprintf(stderr,"epsilon denominator too large.\n");exit(2);}
  // Read each original hyperedge; retain only rank>2 hyperedge nodes.
  // For rank 2, retain one oriented original graph arc.
  int *tmp=malloc((size_t)nRight*sizeof(int));
  if(!tmp){fprintf(stderr,"tmp alloc fail\n");exit(2);}
  int incidences=0;incOffset[0]=0;
  for(int e=0;e<mE;e++){
    int bi,k;
    if(scanf("%d %d",&bi,&k)!=2||bi<=0||k<2||k>nRight)
      {fprintf(stderr,"Bad hyperedge %d\n",e+1);exit(2);}
    rawTotalBenefit+=bi;
    /* Fixed-point 1e6, per-vertex rounded fractional penalties. */
    for(int j=0;j<k;j++){
      if(scanf("%d",&tmp[j])!=1 || tmp[j]<1 || tmp[j]>nRight)
        {fprintf(stderr,"Invalid incidence\n");exit(2);}
      tmp[j]--;
    }
    if(k==2){
      int u=tmp[0],v=tmp[1];
      if(u==v){fprintf(stderr,"Loop not supported\n");exit(2);}
      if(u>v){int t=u;u=v;v=t;}
      pairU[nPair]=u;pairV[nPair]=v;pairBenefit[nPair]=bi;
      nPair++;
    }else{
      hyperSize[nLeft]=k;benefit[nLeft]=bi;
      for(int j=0;j<k;j++)incVertex[incidences++]=tmp[j];
      incOffset[++nLeft]=incidences;
    }
  }
  free(tmp);
  if(incidences+2*nPair!=L){fprintf(stderr,"Incidence mismatch.\n");exit(2);}
  for(int i=0;i<nLeft;i++)benefit[i]*=benefitScale;
  for(int i=0;i<nPair;i++){
    pairBenefit[i]*=benefitScale;
    d2Out[pairU[i]]+=pairBenefit[i];
  }
  for(int e=0;e<nLeft;e++){
    int all=1;
    for(int j=incOffset[e];j<incOffset[e+1];j++){
      int v=incVertex[j];
      if(!seedFlag[v]){
        all=0;
        if(hyperMode==5)penalty[v]+=epsNumer*(benefitScale/(2*epsDenom));
        else fracPenaltyAccumulator[v]+=(long double)epsNumer*benefitScale/((long double)epsDenom*hyperSize[e]);
      }
    }
    if(all)seedBenefit+=benefit[e];
  }
  for(int e=0;e<nPair;e++){
    int u=pairU[e],v=pairV[e];
    if(!seedFlag[u]){
      if(hyperMode==5)penalty[u]+=epsNumer*(benefitScale/(2*epsDenom));
      else fracPenaltyAccumulator[u]+=(long double)epsNumer*benefitScale/((long double)epsDenom*2);
    }
    if(!seedFlag[v]){
      if(hyperMode==5)penalty[v]+=epsNumer*(benefitScale/(2*epsDenom));
      else fracPenaltyAccumulator[v]+=(long double)epsNumer*benefitScale/((long double)epsDenom*2);
    }
    if(seedFlag[u]&&seedFlag[v])seedBenefit+=pairBenefit[e];
  }
  if(hyperMode==6)
    for(int i=0;i<nRight;i++)penalty[i]=(long long)llroundl(fracPenaltyAccumulator[i]);
  free(fracPenaltyAccumulator);
  for(int i=0;i<nRight;i++){
    totalPenalty+=penalty[i];
    if(d2Out[i]>penalty[i])numPositiveTerminal++;
  }
  m=incidences+nPair; // internal arcs
  n=nLeft+nRight;numNodes=n+2;
  // One source arc per original vertex; additional (lambda-decreasing)
  // sink arcs only when c_i(0)=d2Out_i-penalty_i>0.
  numArcs=m+nLeft+nRight+numPositiveTerminal;
  if((long long)numArcs>INT_MAX||(long long)numNodes>INT_MAX)
    {fprintf(stderr,"Graph exceeds int indices.\n");exit(2);}
  source=0;sink=1;
  inSourceSet=malloc((size_t)n);
  bestSourceSet=malloc((size_t)n);
  adjacents=calloc((size_t)numNodes,sizeof(int));
  adjacencyList=malloc((size_t)numNodes*sizeof(Node));
  strongRoots=malloc((size_t)numNodes*sizeof(Root));
  labelCount=calloc((size_t)numNodes,sizeof(int));
  arcList=malloc((size_t)numArcs*sizeof(Arc));
  if(!inSourceSet||!bestSourceSet||!adjacents||!adjacencyList||!strongRoots||!labelCount||!arcList)
    {fprintf(stderr,"Engine allocations failed.\n");exit(2);}
  __int128 scaledTotal=(__int128)rawTotalBenefit*benefitScale;
  if(scaledTotal<=0 || scaledTotal>((__int128)LLONG_MAX/APP_VAL)/8)
    {fprintf(stderr,"64-bit benefit capacity exceeded.\n");exit(5);}
  long long infinity=(long long)(scaledTotal*APP_VAL+1);
  if(((__int128)totalPenalty+scaledTotal+1)*APP_VAL*4>LLONG_MAX)
    {fprintf(stderr,"64-bit bound exceeded.\n");exit(5);}
  for(int i=0;i<numNodes;i++)initializeRoot(&strongRoots[i]);
  for(int i=0;i<numNodes;i++){initializeNode(&adjacencyList[i],i);adjacents[i]=0;}
  for(int i=0;i<numArcs;i++)initializeArc(&arcList[i]);
  int k=0;
  // Reverse of your hyperedge->vertex infinite arcs.
  for(int e=0;e<nLeft;e++)for(int j=incOffset[e];j<incOffset[e+1];j++){
    int v=incVertex[j];Arc *a=&arcList[k++];
    a->from=nLeft+v+2;a->to=e+2;a->intercept=infinity;
    adjacents[a->from]++;adjacents[a->to]++;
  }
  // Reverse of the one-arc compact graph encoding rank-2 edges:
  // original lower-index -> higher-index, reversed higher -> lower.
  for(int e=0;e<nPair;e++){
    Arc *a=&arcList[k++];a->from=nLeft+pairV[e]+2;a->to=nLeft+pairU[e]+2;
    a->intercept=pairBenefit[e]*APP_VAL;
    adjacents[a->from]++;adjacents[a->to]++;
  }
  lastInternalArc=k;
  // Terminal capacities for c_i(lambda)=d2out_i-penalty_i-lambda*q_i.
  // Reverse of original closure: s->i has max(-c_i,0) growing;
  // i->t has max(c_i,0) shrinking.
  for(int i=0;i<nRight;i++){
    Arc *a=&arcList[k++];a->from=source;a->to=nLeft+i+2;
    a->intercept=(d2Out[i]-penalty[i])*APP_VAL;a->slope=denom[i];
    adjacents[a->from]++;adjacents[a->to]++;
    if(d2Out[i]>penalty[i]){
      a=&arcList[k++];a->from=nLeft+i+2;a->to=sink;
      a->intercept=(d2Out[i]-penalty[i])*APP_VAL;a->slope=denom[i];
      adjacents[a->from]++;adjacents[a->to]++;
    }
  }
  for(int e=0;e<nLeft;e++){
    Arc *a=&arcList[k++];a->from=e+2;a->to=sink;
    a->intercept=benefit[e]*APP_VAL;a->slope=0;
    adjacents[a->from]++;adjacents[a->to]++;
  }
  if(k!=numArcs){fprintf(stderr,"Arc count mismatch %d/%d.\n",k,numArcs);exit(2);}
  for(int i=0;i<numNodes;i++)adjacencyList[i].numAdjacent=adjacents[i];
  currLambda=(seedBenefit*APP_VAL)/seedQ;
  if(hasInjectedLambda){
    long long requested=(long long)(injectedLambda*APP_VAL*benefitScale);
    if(requested>currLambda){fprintf(stderr,"Start lambda > seed LB\n");exit(2);}
    if(requested>=0)currLambda=requested;
  }
  for(int i=0;i<n;i++){inSourceSet[i]=1;bestSourceSet[i]=0;}
  for(int i=0;i<nRight;i++)if(seedFlag[i])bestSourceSet[nLeft+i]=1;
  for(int e=0;e<nLeft;e++){
    int all=1;for(int j=incOffset[e];j<incOffset[e+1];j++)if(!seedFlag[incVertex[j]]){all=0;break;}
    if(all)bestSourceSet[e]=1;
  }
  printf("c HYBRID ADSH mode=%d vertices=%d hyperedges=%d (rank2=%d, rank_ge3=%d), original_incidences=%d, seed=%d\n",hyperMode,nRight,nLeft+nPair,nPair,nLeft,L,numSeeds);
  printf("c network_nodes=%d network_arcs=%d internal_arcs=%d source_arcs=%d shrinking_sink_arcs=%d hyperedge_sink_arcs=%d\n",numNodes,numArcs,m,nRight,numPositiveTerminal,nLeft);
  printf("c epsilon=%lld/%lld, common_scale=%lld, digits=%d (problem6 rounded 1e-6, APPROXIMATE)\n",epsNumer,epsDenom,benefitScale,DECIMALS);
  printf("c initial lambda=%.12f\n",(double)currLambda/APP_VAL/benefitScale);
  for(int i=0;i<numArcs;i++)arcList[i].capacity=computeArcCapacity(&arcList[i],currLambda);
  for(int i=0;i<numNodes;i++)createOutOfTree(&adjacencyList[i]);
  for(int i=0;i<numArcs;i++){
    Arc *a=&arcList[i];
    if(a->from==source)addOutOfTreeNode(&adjacencyList[source],a);
    else if(a->to==sink)addOutOfTreeNode(&adjacencyList[sink],a);
    else addOutOfTreeNode(&adjacencyList[a->from],a);
  }
  free(adjacents);adjacents=NULL;
}

static void
simpleInitialization (void) 
{
  int i, size;
  Arc *tempArc;

  size = adjacencyList[source].numOutOfTree;
  for (i=0; i<size; ++i) 
  {
    tempArc = adjacencyList[source].outOfTree[i];
    tempArc->flow = tempArc->capacity;
    adjacencyList[tempArc->to].excess += tempArc->capacity;
  }

  size = adjacencyList[sink].numOutOfTree;
  for (i=0; i<size; ++i)
  {
    tempArc = adjacencyList[sink].outOfTree[i];
    tempArc->flow = tempArc->capacity;
    adjacencyList[tempArc->from].excess -= tempArc->capacity;
  }

  adjacencyList[source].excess = 0;
  adjacencyList[sink].excess = 0;

  for (i=0; i<numNodes; ++i) 
  {
    if (adjacencyList[i].excess > 0) 
    {
        adjacencyList[i].label = 1;
      ++ labelCount[1];

      addToStrongBucket (&adjacencyList[i], strongRoots[1].end);
    }
  }

  adjacencyList[source].label = numNodes;
  adjacencyList[source].breakpoint = 0;
  adjacencyList[sink].label = 0;
  adjacencyList[sink].breakpoint = (numParams+2);
  labelCount[0] = (numNodes - 2) - labelCount[1];
}

static inline int 
addRelationship (Node *newParent, Node *child) 
{
  child->parent = newParent;
  child->next = newParent->childList;
	
//mi cambio

	if (newParent->childList != NULL)
	{
		newParent->childList->prev = child;
	}

//end mi cambio

  newParent->childList = child;

  return 0;
}

static inline void
breakRelationship (Node *oldParent, Node *child) 
{
  Node *current;

  child->parent = NULL;

  if (oldParent->childList == child) 
  {
    oldParent->childList = child->next;
    child->next = NULL;
    return;
  }

  //for (current = oldParent->childList; (current->next != child); current = current->next);
	current = child->prev;

  current->next = child->next;
	if(child->next != NULL) child->next->prev = current;
  child->next = NULL;
}

static void
merge (Node *parent, Node *child, Arc *newArc) 
{
  Arc *oldArc;
  Node *current = child, *oldParent, *newParent = parent;

#ifdef STATS
  ++ numMergers;
#endif

  while (current->parent) 
  {
    oldArc = current->arcToParent;
    current->arcToParent = newArc;
    oldParent = current->parent;
    breakRelationship (oldParent, current);
    addRelationship (newParent, current);
    newParent = current;
    current = oldParent;
    newArc = oldArc;
    newArc->direction = 1 - newArc->direction;
  }

  current->arcToParent = newArc;
  addRelationship (newParent, current);
}


static inline void 
pushUpward (Arc *currentArc, Node *child, Node *parent, const long long resCap) 
{
#ifdef STATS
  ++ numPushes;
#endif

  if (resCap >= child->excess) 
  {
    parent->excess += child->excess;
    currentArc->flow += child->excess;
    child->excess = 0;
    return;
  }

  currentArc->direction = 0;
  parent->excess += resCap;
  child->excess -= resCap;
  currentArc->flow = currentArc->capacity;
  parent->outOfTree[parent->numOutOfTree] = currentArc;
  ++ parent->numOutOfTree;
  breakRelationship (parent, child);

  addToStrongBucket (child, strongRoots[child->label].end);
}


static inline void
pushDownward (Arc *currentArc, Node *child, Node *parent, long long flow) 
{
#ifdef STATS
  ++ numPushes;
#endif

  if (flow >= child->excess) 
  {
    parent->excess += child->excess;
    currentArc->flow -= child->excess;
    child->excess = 0;
    return;
  }

  currentArc->direction = 1;
  child->excess -= flow;
  parent->excess += flow;
  currentArc->flow = 0;
  parent->outOfTree[parent->numOutOfTree] = currentArc;
  ++ parent->numOutOfTree;
  breakRelationship (parent, child);

  addToStrongBucket (child, strongRoots[child->label].end);
}

static void
pushExcess (Node *strongRoot) 
{
  Node *current, *parent;
  Arc *arcToParent;

  for (current = strongRoot; (current->excess && current->parent); current = parent) 
  {
    parent = current->parent;
    arcToParent = current->arcToParent;
    if (arcToParent->direction)
    {
      pushUpward (arcToParent, current, parent, (arcToParent->capacity - arcToParent->flow)); 
    }
    else
    {
      pushDownward (arcToParent, current, parent, arcToParent->flow); 
    }
  }

  if (current->excess > 0) 
  {
    if (!current->next)
    {
      addToStrongBucket (current, strongRoots[current->label].end);
    }
  }
}


static Arc *
findWeakNode (Node *strongNode, Node **weakNode) 
{
  int i, size;
  Arc *out;

  size = strongNode->numOutOfTree;

  for (i=strongNode->nextArc; i<size; ++i) 
  {

#ifdef STATS
    ++ numArcScans;
#endif

    if (adjacencyList[strongNode->outOfTree[i]->to].label == (highestStrongLabel-1)) 
    {
      strongNode->nextArc = i;
      out = strongNode->outOfTree[i];
      (*weakNode) = &adjacencyList[out->to];
      -- strongNode->numOutOfTree;
      strongNode->outOfTree[i] = strongNode->outOfTree[strongNode->numOutOfTree];
      return (out);
    }
    else if (adjacencyList[strongNode->outOfTree[i]->from].label == (highestStrongLabel-1)) 
    {
      strongNode->nextArc = i;
      out = strongNode->outOfTree[i];
      (*weakNode) = &adjacencyList[out->from];
      -- strongNode->numOutOfTree;
      strongNode->outOfTree[i] = strongNode->outOfTree[strongNode->numOutOfTree];
      return (out);
    }
  }

  strongNode->nextArc = strongNode->numOutOfTree;

  return NULL;
}


static void
checkChildren (Node *curNode) 
{
  for ( ; (curNode->nextScan); curNode->nextScan = curNode->nextScan->next)
  {
    if (curNode->nextScan->label == curNode->label)
    {
      return;
    }
    
  } 

  -- labelCount[curNode->label];
  ++  curNode->label;
  ++ labelCount[curNode->label];

#ifdef STATS
  ++ numRelabels;
#endif

  curNode->nextArc = 0;
}

static void
processRoot (Node *strongRoot) 
{
  Node *temp, *strongNode = strongRoot, *weakNode;
  Arc *out;

  strongRoot->nextScan = strongRoot->childList;

  if ((out = findWeakNode (strongRoot, &weakNode)))
  {
    merge (weakNode, strongNode, out);
    pushExcess (strongRoot);
    return;
  }

  checkChildren (strongRoot);
  
  while (strongNode)
  {
    while (strongNode->nextScan) 
    {
      temp = strongNode->nextScan;
      strongNode->nextScan = strongNode->nextScan->next;
      strongNode = temp;
      strongNode->nextScan = strongNode->childList;

      if ((out = findWeakNode (strongNode, &weakNode)))
      {
        merge (weakNode, strongNode, out);
        pushExcess (strongRoot);
        return;
      }

      checkChildren (strongNode);
    }

    if ((strongNode = strongNode->parent))
    {
      checkChildren (strongNode);
    }
  }

  addToStrongBucket (strongRoot, strongRoots[strongRoot->label].end);

  ++ highestStrongLabel;
}

static Node *
getHighestStrongRoot (const int theparam) 
{
  int i;
  Node *strongRoot;

  for (i=highestStrongLabel; i>0; --i) 
  {
    if (strongRoots[i].start->next != strongRoots[i].end)  
    {
      highestStrongLabel = i;
      if (labelCount[i-1]) 
      {
        strongRoot = strongRoots[i].start->next;
        strongRoot->next->prev = strongRoot->prev;
        strongRoot->prev->next = strongRoot->next;
        strongRoot->next = NULL;
        return strongRoot;        
      }

      while (strongRoots[i].start->next != strongRoots[i].end) 
      {

#ifdef STATS
        ++ numGaps;
#endif
        strongRoot = strongRoots[i].start->next;
        strongRoot->next->prev = strongRoot->prev;
        strongRoot->prev->next = strongRoot->next;
        liftAll (strongRoot, theparam);
      }
    }
  }

  if (strongRoots[0].start->next == strongRoots[0].end) 
  {
    return NULL;
  }

  while (strongRoots[0].start->next != strongRoots[0].end) 
  {
    strongRoot = strongRoots[0].start->next;
    strongRoot->next->prev = strongRoot->prev;
    strongRoot->prev->next = strongRoot->next;

    strongRoot->label = 1;
    -- labelCount[0];
    ++ labelCount[1];

#ifdef STATS
    ++ numRelabels;
#endif

    addToStrongBucket (strongRoot, strongRoots[strongRoot->label].end);
  } 

  highestStrongLabel = 1;

  strongRoot = strongRoots[1].start->next;
  strongRoot->next->prev = strongRoot->prev;
  strongRoot->prev->next = strongRoot->next;
  strongRoot->next = NULL;

  return strongRoot;  
}

static void
updateCapacities (const int theparam)
{
  int i, size;
  long long delta;
  Arc *tempArc;
  Node *tempNode;

  long long param =  currLambda ; ///lambdaStart + ((lambdaEnd-lambdaStart) *  ((double)theparam/(numParams-1)));
  size = adjacencyList[source].numOutOfTree;
  for (i=0; i<size; ++i) 
  {
    tempArc = adjacencyList[source].outOfTree[i];
    //delta = (tempArc->capacities[theparam] - tempArc->capacity);
    delta = ( computeArcCapacity(tempArc, param) - tempArc->capacity);
    //delta = overestimate(delta);
    if (delta < 0)
    {
      printf ("c Error on source-adjacent arc (%d, %d): capacity decreases by %f at parameter %d.\n",
        tempArc->from,
        tempArc->to,
        (-delta),
        (theparam+1));
      exit(0);
    }

    tempArc->capacity += delta;
    tempArc->flow += delta;
    adjacencyList[tempArc->to].excess += delta;
    //tempArc->capacity = overestimate(tempArc->capacity);
    //tempArc->flow = overestimate(tempArc->flow);
    //adjacencyList[tempArc->to].excess = overestimate(adjacencyList[tempArc->to].excess);

    if ((adjacencyList[tempArc->to].label < numNodes) && (adjacencyList[tempArc->to].excess > 0))
    {
      pushExcess (&adjacencyList[tempArc->to]);
    }
  }

  size = adjacencyList[sink].numOutOfTree;
  for (i=0; i<size; ++i)
  {
    tempArc = adjacencyList[sink].outOfTree[i];
    //delta = (tempArc->capacities[theparam] - tempArc->capacity);
    delta = (computeArcCapacity(tempArc, param) - tempArc->capacity);
    //delta = overestimate(delta);
    if (delta > 0)
    {
      printf ("c Error on sink-adjacent arc (%d, %d): capacity %d increases to %d at parameter %d.\n",
        tempArc->from,
        tempArc->to,
        tempArc->capacity,
        tempArc->capacity + delta,
        (theparam+1));
      exit(0);
    }

    tempArc->capacity += delta;
    tempArc->flow += delta;
    adjacencyList[tempArc->from].excess -= delta;

    //tempArc->capacity = overestimate(tempArc->capacity);
    //tempArc->flow = overestimate(tempArc->flow);
    //adjacencyList[tempArc->from].excess = overestimate(adjacencyList[tempArc->from].excess);
    if ((adjacencyList[tempArc->from].label < numNodes) && (adjacencyList[tempArc->from].excess > 0))
    {
      pushExcess (&adjacencyList[tempArc->from]);
    }
  }

  highestStrongLabel = (numNodes-1);
}

static long long
computeMinCut (void)
{
  int i;
  long long mincut = 0;

  for (i=0; i<numArcs; ++i) 
  {
    if ((adjacencyList[arcList[i].from].label >= numNodes) && (adjacencyList[arcList[i].to].label < numNodes))
    {
      mincut += arcList[i].capacity;
    }
  }
  return mincut;
}


static void
incrementalCut(void) 
{
  Node *strongRoot;

  double thetime;
  int theparam = 0;
  thetime = timer ();

  //currLambda = overestimate(currLambda); //ceil( currLambda * APP_VAL ) / APP_VAL;
  long long initLambda = currLambda;
  long long bestLambda = currLambda;
  // Preserve the certified seed solution as a fallback (including a zero ratio).
  int iteration = 0;
  printf("c Iteration %d\n", iteration++);
  printf("c Computing mincut for lambda = %.12g\n",(double)currLambda/(APP_VAL*benefitScale));
  while ((strongRoot = getHighestStrongRoot (theparam)))  
  { 
    processRoot (strongRoot);
  }


  long long css = computeNumerator(inSourceSet);
  long long qs = computeSourceWeight(inSourceSet);
  //currLambda = css / qs;

  //printf("c C(S,S)/q(S) = %lld/%lld = %lld\n",css, qs, ceil_div(css, qs));
  long long val = css - checkedMultiply(currLambda,qs,"IPC objective");

  printf("F(lambda) = %.12g\n",(double)val/(APP_VAL*benefitScale));

  while (val > 0)
  {
    // compute new lambda

    printf("c Iteration %d\n", iteration++);
    currLambda = ceil_div(css, qs);

    if (currLambda > bestLambda)
    {
      bestLambda = currLambda;
      copySourceSet();
    }

#ifdef ANYTIME
  double totalTime = timer()-thetime;
  printf("c %d,%d,%.4lf,%.4lf,%.*lf,%.*lf,%d\n", n, m, initTime, totalTime, DECIMALS, (double)initLambda/APP_VAL, DECIMALS, (double)bestLambda/APP_VAL,iteration);
#endif

    printf("c Updating capacities for lambda = %.12g\n", (double)currLambda/(APP_VAL*benefitScale));
    updateCapacities(theparam);

    while ((strongRoot = getHighestStrongRoot (theparam)))  
    { 
      processRoot (strongRoot);
    }
    css = computeNumerator(inSourceSet);
    qs = computeSourceWeight(inSourceSet);
    //mincut = computeMinCut();

    
    val = css - checkedMultiply(currLambda,qs,"IPC objective");
  	printf("F(lambda) = %.12g\n",(double)val/(APP_VAL*benefitScale));
  }


  if (val<0)
  {
    fprintf(stderr,"HPF returned negative max closure value; cut may be inconsistent.\n");
    exit(4);
  }
  double totalTime=timer()-thetime;
  // The chosen hyperedges have to be exactly the contained positive-benefit ones.
  long long num=evalTrueNumerator(bestSourceSet);
  long long den=computeSourceWeight(bestSourceSet);
  if(num<0||den<=0){fprintf(stderr,"Invalid seeded/returned ADSH subset.\n");exit(4);}
  int selected=0, reached=0;
  for (int i=0;i<nLeft;i++) if (bestSourceSet[i]) selected++;
  for (int i=0;i<nPair;i++)
    if(bestSourceSet[nLeft+pairU[i]]&&bestSourceSet[nLeft+pairV[i]]) selected++;
  for (int j=0;j<nRight;j++) if (bestSourceSet[nLeft+j]) reached++;
  printf("c ADSH result (precision-limited unless exact-grid separation verified)\n");
  printf("c lambda* = %.12g = %lld/(%lld*%lld)\n", (double)num/(den*benefitScale), num,den,benefitScale);
  printf("c selected_hyperedges=%d selected_vertices=%d iterations=%d\n",selected,reached,iteration);
  printf("c init_cpu_s=%.6f ipc_cpu_s=%.6f total_cpu_s=%.6f\n",initTime,totalTime,initTime+totalTime);
  printf("s ADSH_RATIO %.12g\n",(double)num/(den*benefitScale));
  if (dumpFileName)
  {
    FILE *out=fopen(dumpFileName,"w");
    if (!out) { perror(dumpFileName); exit(2); }
    dumpSelectedSet(out,bestSourceSet,1);
    fclose(out);
  }
  if (dumpNeighborhoodFileName)
  {
    FILE *out=fopen(dumpNeighborhoodFileName,"w");
    if (!out) { perror(dumpNeighborhoodFileName); exit(2); }
    for (int j=0;j<nRight;j++) if (bestSourceSet[nLeft+j]) fprintf(out,"%d\n",j+1);
    fclose(out);
  }

}

static void
checkOptimality (void) 
{
  int i, check = 1;
  long long mincut = 0, *excess; 

  excess = (long long *) malloc (numNodes * sizeof (long long));
  if (!excess)
  {
    printf ("%s Line %d: Out of memory\n", __FILE__, __LINE__);
    exit (1);
  }

  for (i=0; i<numNodes; ++i)
  {
    excess[i] = 0;
  }

  for (i=0; i<numArcs; ++i) 
  {
    if ((adjacencyList[arcList[i].from].label >= numNodes) && (adjacencyList[arcList[i].to].label < numNodes))
    {
      mincut += arcList[i].capacity;
    }

    if ((arcList[i].flow > arcList[i].capacity) || (arcList[i].flow < 0)) 
    {
      check = 0;
      printf("c Capacity constraint violated on arc (%d, %d)\n", 
        arcList[i].from,
        arcList[i].to);
    }
    excess[arcList[i].from ] -= arcList[i].flow;
    excess[arcList[i].to ] += arcList[i].flow;
  }

  for (i=0; i<numNodes; i++) 
  {
    if ((i != (source)) && (i != (sink))) 
    {
      if (excess[i]) 
      {
        check = 0;
        printf ("c Flow balance constraint violated in node %d. Excess = %lld\n", 
          i+1,
          excess[i]);
      }
    }
  }

  if (check)
  {
    printf ("c\nc Solution checks as feasible.\n");
  }

  check = 1;

  if (excess[sink] != mincut) 
  {
    check = 0;
    printf("c Flow is not optimal - max flow does not equal min cut!\nc\n");
  }

  if (check) 
  {
    printf ("c\nc Solution checks as optimal.\nc \n");
    printf ("s Max Flow            : %lf\n", mincut);
  }

  free (excess);
  excess = NULL;
}


static void
quickSort (Arc **arr, const int first, const int last)
{
  int i, j, left=first, right=last, x1, x2, x3, mid, pivot, pivotval;
  Arc *swap;

  if ((right-left) <= 5)
  {// Bubble sort if 5 elements or less
    for (i=right; (i>left); --i)
    {
      swap = NULL;
      for (j=left; j<i; ++j)
      {
        if (arr[j]->flow < arr[j+1]->flow)
        {
          swap = arr[j];
          arr[j] = arr[j+1];
          arr[j+1] = swap;
        }
      }

      if (!swap)
      {
        return;
      }
    }

    return;
  }

  mid = (first+last)/2;

  x1 = arr[first]->flow; 
  x2 = arr[mid]->flow; 
  x3 = arr[last]->flow;

  pivot = mid;
  
  if (x1 <= x2)
  {
    if (x2 > x3)
    {
      pivot = left;

      if (x1 <= x3)
      {
        pivot = right;
      }
    }
  }
  else
  {
    if (x2 <= x3)
    {
      pivot = right;

      if (x1 <= x3)
      {
        pivot = left;
      }
    }
  }

  pivotval = arr[pivot]->flow;

  swap = arr[first];
  arr[first] = arr[pivot];
  arr[pivot] = swap;

  left = (first+1);

  while (left < right)
  {
    if (arr[left]->flow < pivotval)
    {
      swap = arr[left];
      arr[left] = arr[right];
      arr[right] = swap;
      -- right;
    }
    else
    {
      ++ left;
    }
  }

  swap = arr[first];
  arr[first] = arr[left];
  arr[left] = swap;

  if (first < (left-1))
  {
    quickSort (arr, first, (left-1));
  }
  
  if ((left+1) < last)
  {
    quickSort (arr, (left+1), last);
  }
}

static void
sort (Node * current)
{
  if (current->numOutOfTree > 1)
  {
    quickSort (current->outOfTree, 0, (current->numOutOfTree-1));
  }
}

static void
minisort (Node *current) 
{
  Arc *temp = current->outOfTree[current->nextArc];
  int i, size = current->numOutOfTree, tempflow = temp->flow;

  for(i=current->nextArc+1; ((i<size) && (tempflow < current->outOfTree[i]->flow)); ++i)
  {
    current->outOfTree[i-1] = current->outOfTree[i];
  }
  current->outOfTree[i-1] = temp;
}

static void
decompose (Node *excessNode, const int source, int *iteration) 
{
  Node *current = excessNode;
  Arc *tempArc;
  long long bottleneck = excessNode->excess;

  for ( ;(((int)(current-adjacencyList)) != source) && (current->visited < (*iteration)); 
        current = &adjacencyList[tempArc->from])
  {
    current->visited = (*iteration);
    tempArc = current->outOfTree[current->nextArc];

    if (tempArc->flow < bottleneck)
    {
      bottleneck = tempArc->flow;
    }
  }

  if ((int)((int)(current-adjacencyList)) == source) 
  {
    excessNode->excess -= bottleneck;
    current = excessNode;

    while ((int)((int)(current-adjacencyList)) != source) 
    {
      tempArc = current->outOfTree[current->nextArc];
      tempArc->flow -= bottleneck;

      if (tempArc->flow) 
      {
        minisort(current);
      }
      else 
      {
        ++ current->nextArc;
      }
      current = &adjacencyList[tempArc->from];
    }
    return;
  }

  ++ (*iteration);

  bottleneck = current->outOfTree[current->nextArc]->flow;

  while (current->visited < (*iteration))
  {
    current->visited = (*iteration);
    tempArc = current->outOfTree[current->nextArc];

    if (tempArc->flow < bottleneck)
    {
      bottleneck = tempArc->flow;
    }
    current = &adjacencyList[tempArc->from];
  } 
  
  ++ (*iteration);

  while (current->visited < (*iteration))
  {
    current->visited = (*iteration);

    tempArc = current->outOfTree[current->nextArc];
    tempArc->flow -= bottleneck;

    if (tempArc->flow) 
    {
      minisort(current);
      current = &adjacencyList[tempArc->from];
    }
    else 
    {
      ++ current->nextArc;
      current = &adjacencyList[tempArc->from];
    }
  }
}

static void
recoverFlow (void)
{
  int i, j, iteration = 1;
  Arc *tempArc;
  Node *tempNode;

  for (i=0; i<adjacencyList[sink].numOutOfTree; ++i) 
  {
    tempArc = adjacencyList[sink].outOfTree[i];
    if (adjacencyList[tempArc->from].excess < 0) 
    {
      tempArc->flow -= (long long) (-1 * adjacencyList[tempArc->from].excess); 
      adjacencyList[tempArc->from].excess = 0;
    } 
  }

  for (i=0; i<adjacencyList[source].numOutOfTree; ++i) 
  {
    tempArc = adjacencyList[source].outOfTree[i];
    addOutOfTreeNode (&adjacencyList[tempArc->to], tempArc);
  }

  adjacencyList[source].excess = 0;
  adjacencyList[sink].excess = 0;

  for (i=0; i<numNodes; ++i) 
  {
    tempNode = &adjacencyList[i];

    if ((i == (source)) || (i == (sink)))
    {
      continue;
    }

    if (tempNode->label >= numNodes) 
    {
      tempNode->nextArc = 0;
      if ((tempNode->parent) && (tempNode->arcToParent->flow))
      {
        addOutOfTreeNode (&adjacencyList[tempNode->arcToParent->to], tempNode->arcToParent);
      }

      for (j=0; j<tempNode->numOutOfTree; ++j) 
      {
        if (!tempNode->outOfTree[j]->flow) 
        {
          -- tempNode->numOutOfTree;
          tempNode->outOfTree[j] = tempNode->outOfTree[tempNode->numOutOfTree];
          -- j;
        }
      }

      sort(tempNode);
    }
  }

  for (i=0; i<numNodes; ++i) 
  {
    tempNode = &adjacencyList[i];
    while (tempNode->excess > 0) 
    {
      ++ iteration;
      decompose(tempNode, source, &iteration);
    }
  }
}


static void
displayBreakpoints (void)
{
  int i;
  for (i=0; i<numNodes; ++i)
  {
    printf ("n %d %d\n", (i+1), adjacencyList[i].breakpoint);
  }
}

static void
freeMemory (void)
{
  int i;

  for (i=0; i<numNodes; ++i)
  {
    freeRoot (&strongRoots[i]);
  }

  free (strongRoots);

  for (i=0; i<numNodes; ++i)
  {
    if (adjacencyList[i].outOfTree)
    {
      free (adjacencyList[i].outOfTree);
    }
  }

	
  if (adjacencyList != NULL)
	{
		free(adjacencyList);
	}

  if (labelCount != NULL)
	{
		free(labelCount);
	}

  if (arcList != NULL)
	{
		free(arcList);
	}

  if (degrees != NULL)
	{
		free(degrees);
	}
  if (weights != NULL)
	{
		free(weights);
	}
  if (values != NULL)
	{
		free(values);
	}
  if (inSourceSet != NULL)
	{
		free(inSourceSet);
	}
  if (bestSourceSet != NULL)
	{
		free(bestSourceSet);
	}
}

void printHelp(int argc,char*argv[]){
 printf("Usage: %s [--accuracy N] [--dumpVertices FILE] [--dumpHyperedges FILE] < instance\n",argv[0]);
 printf("Input n_vertices m_hyperedges total_incidences mode(5,6) epsilon_numerator epsilon_denominator\n");
 printf("Then n lines q_i seed_flag; then m lines b_e rank v1 ... v_rank (1-based IDs).\n");
 printf("Mode 5: degree-volume penalty eps * ordinary degree/2.\n");
 printf("Mode 6: fractional volume penalty eps * sum incident 1/rank.\n");
 printf("All benefit, denominator weights integer >0; seed set nonempty.\n");
}
void parseParameters(int argc,char**argv){
 for(int i=1;i<argc;i++){
  if(!strcmp(argv[i],"--help")){printHelp(argc,argv);exit(0);}
  else if(!strcmp(argv[i],"--accuracy")&&i+1<argc){
   int d=atoi(argv[++i]);if(d<0||d>9){fprintf(stderr,"accuracy 0..9\n");exit(2);}
   DECIMALS=d;APP_VAL=1;for(int j=0;j<d;j++)APP_VAL*=10;
  }
  else if(!strcmp(argv[i],"--dumpVertices")&&i+1<argc)dumpNeighborhoodFileName=argv[++i];
  else if(!strcmp(argv[i],"--dumpHyperedges")&&i+1<argc)dumpFileName=argv[++i];
  else if(!strcmp(argv[i],"--startLambda")&&i+1<argc){
   injectedLambda=atof(argv[++i]);hasInjectedLambda=1;
   if(injectedLambda<0){fprintf(stderr,"start lambda nonnegative\n");exit(2);}
  }
  else {fprintf(stderr,"Unknown option %s\n",argv[i]);exit(2);}
 }
}
int 
main(int argc, char ** argv) 
{

  parseParameters(argc, argv);
  printf ("c Incremental parametric HPF for anchored densest subhypergraph\n");
	
  double thetime = timer();
  readGraphFile();

#ifdef PROGRESS
  printf ("c Finished reading file.\n"); fflush (stdout);
#endif

  simpleInitialization ();

#ifdef PROGRESS
  printf ("c Finished initialization.\n"); fflush (stdout);
#endif

  initTime = timer()-thetime;
  incrementalCut();

#ifdef PROGRESS
  printf ("c Finished phase 1.\n"); fflush (stdout);
#endif


#ifdef RECOVER_FLOW
  recoverFlow();
  checkOptimality ();
#endif

  //printf ("c Number of nodes     : %d\n", numNodes);
  //printf ("c Number of arcs      : %d\n", numArcs);
#ifdef STATS
  printf ("c Number of arc scans : %lld\n", numArcScans);
  printf ("c Number of mergers   : %d\n", numMergers);
  printf ("c Number of pushes    : %lld\n", numPushes);
  printf ("c Number of relabels  : %d\n", numRelabels);
  printf ("c Number of gaps      : %d\n", numGaps);
#endif

#ifdef BREAKPOINTS
  displayBreakpoints ();
#endif

  freeMemory ();
  free(seedFlag);free(hyperSize);free(incOffset);free(incVertex);
  free(benefit);free(penalty);free(denom);

  return 0;
}

