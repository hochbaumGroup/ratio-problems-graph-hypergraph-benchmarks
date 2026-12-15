/*************************************************************************
 * Incremental Parametric Cut (IPC) procedure -- Version 2 engine, shared Sel / Hy / HGV hypergraph engine
 *
 * Input/output adapted from archived IPC-Hypergraph.c (Sel formulation).
 *
 * Changes with respect to Version 1.0:
 *   - arcs are 24 bytes: endpoints, 64-bit flow and capacity (exact integers scaled by APP_VAL),
 *     with the direction flag in the top bit of `to`;
 *   - nodes are 48 bytes and use 4-byte indices instead of pointers;
 *   - root buckets are FIFO queues of node indices;
 *   - out-of-tree entries are 4-byte arc indices;
 *   - list of live nodes compacted after each cut;
 *   - the capacity update between iterations is done in two passes over the nodes of S (see
 *     updateCapacities), instead of one walk to the root of the tree per node;
 *   - selection objective measured via live auxiliary and vertex nodes.
 *
 * Copyright (c) 2024. The Regents of the University of California (Regents). All Rights Reserved.
 * See LICENSE.md.
 *************************************************************************/
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>
#include <sys/resource.h>
#include <math.h>
/* 2026 experimental adaptation: Sel, Hy, HGV. Original Regents notice retained. */

typedef unsigned int uint;
typedef long long ll;
#define NONE 0xffffffffu
#define INBUCKET_END 0xfffffffeu   /* `next` of the last node in a bucket: non-NONE means "in a bucket" */
#define DIRBIT 0x80000000u

typedef struct { uint from, toDir; ll flow, capacity; } Arc;   /* 24 bytes */
typedef struct
{
    ll excess;
    uint parent, childList, nextScan, arcToParent, next, prev, numOutOfTree, nextArc, oot;
} Node;                                                         /* 48 bytes */
typedef uint Oot;
typedef struct { uint start, end; } Root;

static ll APP_VAL = 10000LL;
static int DECIMALS = 4;
static int n, m, numNodes, numArcs, hasInjectedLambda;
static uint source = 0, sink = 1;
static double injectedLambda = 0.0;
static ll currLambda = 0;
static uint highestStrongLabel = 1, maxStrongBucket = 0;
static Node *nodes; static Arc *arcs; static Oot *oot; static Root *strongRoots;
static int *labels, *labelCount;
static int nLeft,nRight,hyperMode;
static int *seedFlag,*hyperSize,*incOffset,*incVertex;
static ll *benefit,*penalty,*denom;
static ll benefitScale=1,totalPenalty,totalQ,seedBenefit,seedQ,epsNumer,epsDenom=1,rawTotalBenefit;
static const char *dumpVertices,*dumpHyperedges;
static ll capLimit;
enum { SEL, HY, HGV };
static int formulation=SEL, wideLCM=0, approximate=0, edgeCount, incidenceCount;
static int *auxIndex;
static uint *sourceArc,*sinkArc,*liveEdge,numLiveEdge;
static ll *intercept,*hgvSink;
static int rankTwo;
static ll lcmBound=1000000;
static char *bestSourceSet;
static ll bestCSS, bestQS;
static uint *liveVert, numLiveVert;   /* internal arcs inside S, vertices in S */

static inline uint arcTo(const Arc *a) { return a->toDir & ~DIRBIT; }
static inline uint arcDir(const Arc *a) { return a->toDir >> 31; }
static inline void setDir(Arc *a, uint d) { a->toDir = (a->toDir & ~DIRBIT) | (d ? DIRBIT : 0); }
static inline ll lmax(ll a, ll b) { return a > b ? a : b; }
/* b > 0; C division truncates toward zero, so adjust for negative a */
static inline ll ceil_div(ll a, ll b) { return (a >= 0) ? (a + b - 1) / b : -((-a) / b); }
static inline ll floor_div(ll a, ll b) { return (a >= 0) ? a / b : -((-a + b - 1) / b); }

static ll checked(__int128 x) { if(x>LLONG_MAX || x<LLONG_MIN) { fputs("64-bit arithmetic overflow\n",stderr); exit(5); } return (ll)x; }
static ll vertexCapacity(uint v,ll param,int isSource) {
    __int128 c=(__int128)param*denom[v]-intercept[v];
    if(!isSource) c=formulation==HGV ? hgvSink[v] : -c;
    if(c<0) c=0;
    if(c>capLimit){fputs("Terminal capacity bound exceeded\n",stderr);exit(5);}
    return (ll)c;
}
static inline void addOutOfTreeNode(uint v, uint a)
{
    Oot *e = &oot[nodes[v].oot + nodes[v].numOutOfTree++];
    *e = a;
}
static inline void addToStrongBucket(uint v, uint label)
{
    if (label > maxStrongBucket) maxStrongBucket = label;
    Root *b = &strongRoots[label];
    if (b->start != NONE) { nodes[b->end].next = v; b->end = v; } else { b->start = b->end = v; }
    nodes[v].next = INBUCKET_END;
}
static inline uint popBucket(uint label)   /* remove the first node; returns it */
{
    Root *b = &strongRoots[label]; uint r = b->start;
    b->start = (nodes[r].next == INBUCKET_END) ? NONE : nodes[r].next;
    if (b->start == NONE) b->end = NONE;
    return r;
}
static inline void addRelationship(uint np, uint c)
{
    nodes[c].parent = np; nodes[c].next = nodes[np].childList;
    if (nodes[np].childList != NONE) nodes[nodes[np].childList].prev = c;
    nodes[np].childList = c;
}
static inline void breakRelationship(uint op, uint c)
{
    nodes[c].parent = NONE;
    if (nodes[op].childList == c) { nodes[op].childList = nodes[c].next; nodes[c].next = NONE; return; }
    uint cur = nodes[c].prev;
    nodes[cur].next = nodes[c].next;
    if (nodes[c].next != NONE) nodes[nodes[c].next].prev = cur;
    nodes[c].next = NONE;
}
static void liftAll(uint root)
{
    uint temp, cur = root;
    nodes[cur].nextScan = nodes[cur].childList;
    --labelCount[labels[cur]]; labels[cur] = numNodes;
    for (; cur != NONE; cur = nodes[cur].parent)
        while (nodes[cur].nextScan != NONE)
        {
            temp = nodes[cur].nextScan; nodes[cur].nextScan = nodes[temp].next; cur = temp;
            nodes[cur].nextScan = nodes[cur].childList;
            --labelCount[labels[cur]]; labels[cur] = numNodes;
        }
}
static void merge(uint parent, uint child, uint newArc)
{
    uint oldArc, cur = child, oldParent, newParent = parent;
    while (nodes[cur].parent != NONE)
    {
        oldArc = nodes[cur].arcToParent; nodes[cur].arcToParent = newArc;
        oldParent = nodes[cur].parent;
        breakRelationship(oldParent, cur); addRelationship(newParent, cur);
        newParent = cur; cur = oldParent; newArc = oldArc;
        setDir(&arcs[newArc], 1 - arcDir(&arcs[newArc]));
    }
    nodes[cur].arcToParent = newArc; addRelationship(newParent, cur);
}
static inline void pushUpward(uint a, uint child, uint parent, ll resCap)
{
    if (resCap >= nodes[child].excess)
    { nodes[parent].excess += nodes[child].excess; arcs[a].flow += nodes[child].excess; nodes[child].excess = 0; return; }
    setDir(&arcs[a], 0);
    nodes[parent].excess += resCap; nodes[child].excess -= resCap;
    arcs[a].flow = arcs[a].capacity;
    addOutOfTreeNode(parent, a); breakRelationship(parent, child);
    addToStrongBucket(child, labels[child]);
}
static inline void pushDownward(uint a, uint child, uint parent, ll flow)
{
    if (flow >= nodes[child].excess)
    { nodes[parent].excess += nodes[child].excess; arcs[a].flow -= nodes[child].excess; nodes[child].excess = 0; return; }
    setDir(&arcs[a], 1);
    nodes[child].excess -= flow; nodes[parent].excess += flow;
    arcs[a].flow = 0;
    addOutOfTreeNode(parent, a); breakRelationship(parent, child);
    addToStrongBucket(child, labels[child]);
}
static void pushExcess(uint root)
{
    uint cur, parent;
    for (cur = root; nodes[cur].excess && nodes[cur].parent != NONE; cur = parent)
    {
        parent = nodes[cur].parent; uint a = nodes[cur].arcToParent;
        if (arcDir(&arcs[a])) pushUpward(a, cur, parent, arcs[a].capacity - arcs[a].flow);
        else pushDownward(a, cur, parent, arcs[a].flow);
    }
    if (nodes[cur].excess > 0 && nodes[cur].next == NONE) addToStrongBucket(cur, labels[cur]);
}
static uint findWeakNode(uint sn, uint *weak)
{
    uint i, size = nodes[sn].numOutOfTree; int want = (int)highestStrongLabel - 1;
    Oot *L = &oot[nodes[sn].oot];
    for (i = nodes[sn].nextArc; i < size; ++i)
    {
        uint a = L[i], to = arcTo(&arcs[a]), from = arcs[a].from;
        if (labels[to] == want)
        { nodes[sn].nextArc = i; *weak = to; --nodes[sn].numOutOfTree; L[i] = L[nodes[sn].numOutOfTree]; return a; }
        else if (labels[from] == want)
        { nodes[sn].nextArc = i; *weak = from; --nodes[sn].numOutOfTree; L[i] = L[nodes[sn].numOutOfTree]; return a; }
    }
    nodes[sn].nextArc = nodes[sn].numOutOfTree;
    return NONE;
}
static void checkChildren(uint cur)
{
    const int lab = labels[cur];
    for (; nodes[cur].nextScan != NONE; nodes[cur].nextScan = nodes[nodes[cur].nextScan].next)
        if (labels[nodes[cur].nextScan] == lab) return;
    --labelCount[lab]; labels[cur] = lab + 1; ++labelCount[lab + 1];
    nodes[cur].nextArc = 0;
}
static void processRoot(uint root)
{
    uint temp, sn = root, weak, out;
    nodes[root].nextScan = nodes[root].childList;
    if ((out = findWeakNode(root, &weak)) != NONE) { merge(weak, sn, out); pushExcess(root); return; }
    checkChildren(root);
    while (sn != NONE)
    {
        while (nodes[sn].nextScan != NONE)
        {
            temp = nodes[sn].nextScan; nodes[sn].nextScan = nodes[temp].next; sn = temp;
            nodes[sn].nextScan = nodes[sn].childList;
            if ((out = findWeakNode(sn, &weak)) != NONE) { merge(weak, sn, out); pushExcess(root); return; }
            checkChildren(sn);
        }
        sn = nodes[sn].parent;
        if (sn != NONE) checkChildren(sn);
    }
    addToStrongBucket(root, labels[root]);
    ++highestStrongLabel;
}
static uint getHighestStrongRoot(void)
{
    uint i, r;
    for (i = highestStrongLabel; i > 0; --i)
        if (strongRoots[i].start != NONE)
        {
            highestStrongLabel = i;
            if (labelCount[i - 1]) { r = popBucket(i); nodes[r].next = NONE; return r; }
            while (strongRoots[i].start != NONE) { r = popBucket(i); liftAll(r); }
        }
    if (strongRoots[0].start == NONE) return NONE;
    while (strongRoots[0].start != NONE)
    {
        r = popBucket(0);
        labels[r] = 1; --labelCount[0]; ++labelCount[1];
        addToStrongBucket(r, 1);
    }
    highestStrongLabel = 1;
    r = popBucket(1); nodes[r].next = NONE;
    return r;
}
static void solve(void) { uint r; while ((r = getHighestStrongRoot()) != NONE) processRoot(r); }

/* Capacity update between iterations. Lazy two-pass update, O(live vertices) for any tree depth, same flows as
 * one walk to the root per vertex:
 *   pass 1: apply the source-arc and sink-arc changes of every live vertex; from each vertex that has excess, walk up
 *           marking unmarked ancestors (stop at the first marked vertex or at the root); walks stored top-down;
 *   pass 2: read the list backwards (children before parents) and push each vertex's accumulated excess over one
 *           arc; roots left with excess enter the strong buckets. Extra memory: 8 bytes per vertex. */
static uint *mkList, *mkStamp, mkEpoch = 0;
static void updateCapacities(void)
{
    ll param = currLambda;
    if((__int128)param*totalQ+(__int128)totalPenalty*APP_VAL>LLONG_MAX/8){fputs("Total terminal capacity bound exceeded\n",stderr);exit(5);}
    maxStrongBucket = 0;
    ++mkEpoch;
    uint len = 0;
    for (uint k = 0; k < numLiveVert; ++k)
    {
        uint vi=liveVert[k], v=vi+2;
        if(labels[v]>=numNodes || vi<(uint)nLeft) continue;
        uint j=vi-nLeft, a=sourceArc[j];
        ll delta=vertexCapacity(j,param,1)-arcs[a].capacity;
        if(delta<0){fputs("Source capacity decreases\n",stderr);exit(5);}
        arcs[a].capacity+=delta;arcs[a].flow+=delta;nodes[v].excess+=delta;
        a=sinkArc[j];
        if(a!=NONE && formulation==HY){
            delta=vertexCapacity(j,param,0)-arcs[a].capacity;
            if(delta>0){fputs("Sink capacity increases\n",stderr);exit(5);}
            arcs[a].capacity+=delta;arcs[a].flow+=delta;nodes[v].excess-=delta;
        }
        if (nodes[v].excess <= 0) continue;             /* nothing to push */
        uint st = len;
        for (uint cur = v; cur != NONE && mkStamp[cur] != mkEpoch; cur = nodes[cur].parent) { mkStamp[cur] = mkEpoch; mkList[len++] = cur; }
        for (uint x = st, y = len; x + 1 < y; ++x) { --y; uint t = mkList[x]; mkList[x] = mkList[y]; mkList[y] = t; }
    }
    for (uint h = len; h-- > 0; )
    {
        uint cur = mkList[h];
        if (nodes[cur].excess <= 0) continue;
        if (nodes[cur].parent == NONE) { if (nodes[cur].next == NONE) addToStrongBucket(cur, labels[cur]); continue; }
        uint parent = nodes[cur].parent, a = nodes[cur].arcToParent;
        if (arcDir(&arcs[a])) pushUpward(a, cur, parent, arcs[a].capacity - arcs[a].flow);
        else pushDownward(a, cur, parent, arcs[a].flow);
    }
    highestStrongLabel = maxStrongBucket;
}

static long long lcm_safe(long long a,long long b) {
  long long x=a,y=b; while(y){ long long t=x%y;x=y;y=t; }
  __int128 z=(__int128)a/x*b;
  if(z>lcmBound) { fprintf(stderr,"LCM scale exceeds configured bound %lld.\n",lcmBound); exit(2); }
  return (long long)z;
}

static void *alloc(size_t n,size_t z) { void *p=calloc(n?n:1,z); if(!p){fputs("Allocation failed\n",stderr);exit(2);}return p; }
static void set_arc(uint a,uint from,uint to,ll c,uint *incid){arcs[a]=(Arc){from,to|DIRBIT,0,c};++incid[from];++incid[to];}
/* Buffered whitespace-delimited signed integer input. No locale-dependent conversion. */
static unsigned char inputBuffer[1<<16]; static size_t inputPos,inputLen;
static int nextChar(void){if(inputPos==inputLen){inputLen=fread(inputBuffer,1,sizeof(inputBuffer),stdin);inputPos=0;if(!inputLen)return EOF;}return inputBuffer[inputPos++];}
static ll readLL(void){int c;do{c=nextChar();}while(c==' '||c=='\t'||c=='\r'||c=='\n'||c=='\v'||c=='\f');
 int neg=0;if(c=='-'||c=='+'){neg=c=='-';c=nextChar();}if(c<'0'||c>'9'){fputs("Invalid or truncated numeric input\n",stderr);exit(2);}
 __int128 x=0;do{x=x*10+c-'0';if(x>(__int128)LLONG_MAX+neg){fputs("Input integer overflow\n",stderr);exit(2);}c=nextChar();}while(c>='0'&&c<='9');
 if(c!=EOF&&c!=' '&&c!='\t'&&c!='\r'&&c!='\n'&&c!='\v'&&c!='\f'){fputs("Invalid numeric separator\n",stderr);exit(2);}return (ll)(neg?-x:x);}
static int readI(void){ll x=readLL();if(x<INT_MIN||x>INT_MAX){fputs("Input index overflow\n",stderr);exit(2);}return (int)x;}
static void readGraphFile(void)
{
  int nV=readI(),mE=readI(),L=readI();hyperMode=readI();epsNumer=readLL();epsDenom=readLL();
  if(nV<1||mE<1||L<0||(hyperMode!=5&&hyperMode!=6)||epsNumer<0||epsDenom<=0||
    (ll)nV+mE+2>INT_MAX||(ll)2*L+2LL*nV+mE>INT_MAX){fputs("Invalid header\n",stderr);exit(2);}
  if(approximate && formulation!=HY){fputs("--approx only valid with Hy\n",stderr);exit(2);}
  lcmBound=wideLCM||formulation==HY?1000000000000LL:1000000;
  nRight=nV;edgeCount=mE;incidenceCount=L;
  seedFlag=alloc(nV,sizeof(int));hyperSize=alloc(mE,sizeof(int));incOffset=alloc((size_t)mE+1,sizeof(int));incVertex=alloc(L,sizeof(int));
  benefit=alloc(mE,sizeof(ll));penalty=alloc(nV,sizeof(ll));denom=alloc(nV,sizeof(ll));auxIndex=alloc(mE,sizeof(int));
  intercept=alloc(nV,sizeof(ll));hgvSink=alloc(nV,sizeof(ll));sourceArc=alloc(nV,sizeof(uint));sinkArc=alloc(nV,sizeof(uint));
  int numSeeds=0;for(int v=0;v<nV;v++){int qi=readI(),sd=readI();if(qi<=0||(sd!=0&&sd!=1)){fputs("Invalid vertex\n",stderr);exit(2);}seedFlag[v]=sd;denom[v]=qi;totalQ+=qi;numSeeds+=sd;if(sd)seedQ+=qi;}
  if(!numSeeds){fputs("Empty seed set\n",stderr);exit(2);}
  ll eps2=checked((__int128)2*epsDenom);
  benefitScale=(formulation==HGV||(formulation==HY&&approximate&&hyperMode==6))?1000000:eps2;
  if(benefitScale>lcmBound || (formulation==HGV && benefitScale%eps2)){fputs("Unsupported epsilon scale\n",stderr);exit(2);}
  int pos=0;nLeft=0;rankTwo=0;
  for(int e=0;e<mE;e++){
    int bi=readI(),k=readI();if(bi<=0||k<(formulation==SEL?1:2)||k>nV||k>L-pos){fputs("Invalid hyperedge\n",stderr);exit(2);}
    benefit[e]=bi;rawTotalBenefit+=bi;hyperSize[e]=k;incOffset[e]=pos;
    if(k==2)rankTwo++;
    auxIndex[e]=(formulation!=SEL&&k==2)?-1:nLeft++;
    if(hyperMode==6&&formulation!=HGV&&!approximate)benefitScale=lcm_safe(benefitScale,checked((__int128)k*epsDenom));
    for(int j=0;j<k;j++){int v=readI();if(v<1||v>nV){fputs("Invalid incidence\n",stderr);exit(2);}incVertex[pos++]=v-1;}
  }
  incOffset[mE]=pos;if(pos!=L){fputs("Incidence count mismatch\n",stderr);exit(2);}
  __int128 scaledTotal=(__int128)rawTotalBenefit*benefitScale;
  if(scaledTotal<=0||scaledTotal>((__int128)LLONG_MAX/APP_VAL)/8){fputs("64-bit benefit capacity exceeded\n",stderr);exit(5);}
  ll infinity=(ll)(scaledTotal*APP_VAL+1);capLimit=LLONG_MAX/8;
  long double *frac=(formulation==HY&&approximate&&hyperMode==6)?alloc(nV,sizeof(long double)):NULL;
  for(int e=0;e<mE;e++){
    int k=hyperSize[e],all=1;benefit[e]=checked((__int128)benefit[e]*benefitScale);
    for(int j=incOffset[e];j<incOffset[e+1];j++){
      int v=incVertex[j];if(formulation==HGV)hgvSink[v]=checked((__int128)hgvSink[v]+benefit[e]/k);
      if(!seedFlag[v]){all=0;ll div=hyperMode==5?eps2:checked((__int128)epsDenom*k);
        if(frac)frac[v]+=(long double)epsNumer*benefitScale/div;
        else penalty[v]=checked((__int128)penalty[v]+(__int128)epsNumer*(benefitScale/div));}
    }
    if(all)seedBenefit=checked((__int128)seedBenefit+benefit[e]);
    if(formulation==HY&&k==2){int u=incVertex[incOffset[e]],v=incVertex[incOffset[e]+1];if(v<u)u=v;intercept[u]=checked((__int128)intercept[u]+benefit[e]);}
  }
  if(frac){for(int v=0;v<nV;v++){if(frac[v]>(long double)LLONG_MAX/2){fputs("Fractional penalty overflow\n",stderr);exit(5);}penalty[v]=llroundl(frac[v]);}free(frac);}
  int positive=0;
  for(int v=0;v<nV;v++){totalPenalty=checked((__int128)totalPenalty+penalty[v]);intercept[v]=checked(((__int128)intercept[v]-penalty[v])*APP_VAL);hgvSink[v]=checked((__int128)hgvSink[v]*APP_VAL);if(intercept[v]>0)positive++;sinkArc[v]=NONE;}
  if(((__int128)totalPenalty+scaledTotal+1)*APP_VAL*4>LLONG_MAX){fputs("64-bit conservative graph-bound exceeded\n",stderr);exit(5);}
  m=formulation==SEL?L:formulation==HY?L-rankTwo:2*(L-rankTwo);
  n=nLeft+nRight;numNodes=n+2;numArcs=m+nRight+(formulation==HGV?nRight:nLeft+(formulation==HY?positive:0));
  nodes=alloc(numNodes,sizeof(Node));arcs=alloc(numArcs,sizeof(Arc));labels=alloc(numNodes,sizeof(int));labelCount=alloc((size_t)numNodes+1,sizeof(int));strongRoots=alloc((size_t)numNodes+1,sizeof(Root));bestSourceSet=alloc(n,1);
  for(int i=0;i<=numNodes;i++)strongRoots[i].start=strongRoots[i].end=NONE;
  for(int i=0;i<numNodes;i++){Node*x=&nodes[i];x->parent=x->childList=x->nextScan=x->arcToParent=x->next=x->prev=NONE;}
  uint*incid=alloc(numNodes,sizeof(uint));uint k=0;
  /* Preserve legacy ordering: higher-rank Hy implications before rank-two arcs. */
  for(int e=0;e<mE;e++){
    int sz=hyperSize[e];ll per=formulation==HGV?checked(((__int128)benefit[e]+sz/2)/sz*APP_VAL):0;
    if(auxIndex[e]>=0){uint a=auxIndex[e]+2;for(int j=incOffset[e];j<incOffset[e+1];j++){uint v=nLeft+incVertex[j]+2;
      if(formulation==HGV)set_arc(k++,a,v,per,incid);
      set_arc(k++,v,a,infinity,incid);}}
    else if(formulation==HGV){uint u=nLeft+incVertex[incOffset[e]]+2,v=nLeft+incVertex[incOffset[e]+1]+2;set_arc(k++,u,v,per,incid);set_arc(k++,v,u,per,incid);}
  }
  if(formulation==HY)for(int e=0;e<mE;e++)if(auxIndex[e]<0){uint u=nLeft+incVertex[incOffset[e]]+2,v=nLeft+incVertex[incOffset[e]+1]+2;if(u>v){uint t=u;u=v;v=t;}set_arc(k++,v,u,checked((__int128)benefit[e]*APP_VAL),incid);}
  if(k!=(uint)m){fputs("Internal arc count mismatch\n",stderr);exit(2);}
  currLambda=checked((__int128)seedBenefit*APP_VAL)/seedQ;
  if(hasInjectedLambda){long double req=(long double)injectedLambda*APP_VAL*benefitScale;if(req<0||req>currLambda){fputs("Invalid start lambda\n",stderr);exit(2);}currLambda=(ll)req;}
  if((__int128)currLambda*totalQ+(__int128)totalPenalty*APP_VAL>LLONG_MAX/8){fputs("Conservative capacity bound exceeded\n",stderr);exit(5);}
  if(formulation==SEL)for(int e=0;e<mE;e++)set_arc(k++,auxIndex[e]+2,sink,checked((__int128)benefit[e]*APP_VAL),incid);
  for(int v=0;v<nV;v++){sourceArc[v]=k;set_arc(k++,source,nLeft+v+2,vertexCapacity(v,currLambda,1),incid);
    if(formulation==HY&&intercept[v]>0){sinkArc[v]=k;set_arc(k++,nLeft+v+2,sink,vertexCapacity(v,currLambda,0),incid);}}
  if(formulation==HY)for(int e=0;e<mE;e++)if(auxIndex[e]>=0)set_arc(k++,auxIndex[e]+2,sink,checked((__int128)benefit[e]*APP_VAL),incid);
  if(formulation==HGV)for(int v=0;v<nV;v++){sinkArc[v]=k;set_arc(k++,nLeft+v+2,sink,vertexCapacity(v,currLambda,0),incid);}
  if(k!=(uint)numArcs){fputs("Arc count mismatch\n",stderr);exit(2);}
  for(int v=0;v<nV;v++)bestSourceSet[nLeft+v]=seedFlag[v];
  for(int e=0;e<mE;e++)if(auxIndex[e]>=0){int all=1;for(int j=incOffset[e];j<incOffset[e+1];j++)if(!seedFlag[incVertex[j]]){all=0;break;}bestSourceSet[auxIndex[e]]=all;}
  bestCSS=checked((__int128)seedBenefit*APP_VAL);bestQS=seedQ;
  {size_t off=0;for(int i=0;i<numNodes;i++){nodes[i].oot=(uint)off;off+=incid[i];if(off>UINT_MAX){fputs("Incidence offset overflow\n",stderr);exit(5);}} free(incid);oot=alloc(off,sizeof(Oot));}
    for (int i = 0; i < numArcs; i++)
    {
        uint from = arcs[i].from, to = arcTo(&arcs[i]);
        if (to == source || from == sink || from == to) continue;
        if (from == source) addOutOfTreeNode(from, i);
        else if (to == sink) addOutOfTreeNode(to, i);
        else addOutOfTreeNode(from, i);
    }
    /* simple initialization */
    for (uint i = 0; i < nodes[source].numOutOfTree; i++)
    {
        uint a = oot[nodes[source].oot + i];
        arcs[a].flow = arcs[a].capacity; nodes[arcTo(&arcs[a])].excess += arcs[a].capacity;
    }
    for (uint i = 0; i < nodes[sink].numOutOfTree; i++)
    {
        uint a = oot[nodes[sink].oot + i];
        arcs[a].flow = arcs[a].capacity; nodes[arcs[a].from].excess -= arcs[a].capacity;
    }
    nodes[source].excess = 0; nodes[sink].excess = 0;
    for (int i = 0; i < numNodes; i++)
        if (nodes[i].excess > 0) { labels[i] = 1; ++labelCount[1]; addToStrongBucket(i, 1); }
    labels[source] = numNodes; labels[sink] = 0;
    labelCount[0] = (numNodes - 2) - labelCount[1];

  liveVert=alloc(n,sizeof(uint));mkList=alloc((size_t)n+1,sizeof(uint));mkStamp=alloc((size_t)numNodes+1,sizeof(uint));
  for(int i=0;i<n;i++)liveVert[i]=i;
  numLiveVert=n;
  liveEdge=alloc(edgeCount,sizeof(uint));for(int e=0;e<edgeCount;e++)liveEdge[e]=e;numLiveEdge=edgeCount;
  printf("c ADSH mode=%d vertices=%d hyperedges=%d incidences=%d seed=%d\n",hyperMode,nRight,edgeCount,incidenceCount,numSeeds);
  printf("c network_nodes=%d network_arcs=%d internal_arcs=%d rank2=%d\n",numNodes,numArcs,m,rankTwo);
  printf("c epsilon=%lld/%lld, common_scale=%lld, digits=%d, formulation=%s, approximate=%d\n",epsNumer,epsDenom,benefitScale,DECIMALS,formulation==SEL?"Sel":formulation==HY?"Hy":"HGV",formulation==HGV||approximate);
}
static void measureS(ll *css,ll *qs){
  __int128 c=0;ll q=0;uint w=0;
  for(uint k=0;k<numLiveVert;k++){uint i=liveVert[k];if(labels[i+2]>=numNodes)continue;liveVert[w++]=i;
    if(i>=(uint)nLeft){uint v=i-nLeft;c-=penalty[v];q+=denom[v];}}
  numLiveVert=w;w=0;
  for(uint k=0;k<numLiveEdge;k++){uint e=liveEdge[k];int all=1;
    /* Sel and Hy positive-benefit auxiliary nodes coincide with contained edges.
       HGV has no such property; test actual incidence membership. */
    if(formulation!=HGV&&auxIndex[e]>=0)all=labels[auxIndex[e]+2]<numNodes;
    else for(int j=incOffset[e];j<incOffset[e+1];j++)if(labels[nLeft+incVertex[j]+2]>=numNodes){all=0;break;}
    if(all){c+=benefit[e];liveEdge[w++]=e;}}
  numLiveEdge=w;*css=checked(c*APP_VAL);*qs=q;
}
static void copySourceSet(ll c,ll q){ for(int i=0;i<n;i++)bestSourceSet[i]=labels[i+2]<numNodes;bestCSS=c;bestQS=q; }
static double timer(void){struct rusage r;getrusage(RUSAGE_SELF,&r);return r.ru_utime.tv_sec+1e-6*r.ru_utime.tv_usec;}
int main(int argc,char **argv){
  for(int i=1;i<argc;i++){
    if(!strcmp(argv[i],"--accuracy")&&i+1<argc){DECIMALS=atoi(argv[++i]);if(DECIMALS<0||DECIMALS>9)return 2;APP_VAL=1;for(int j=0;j<DECIMALS;j++)APP_VAL*=10;}
    else if(!strcmp(argv[i],"--dumpVertices")&&i+1<argc)dumpVertices=argv[++i];
    else if(!strcmp(argv[i],"--dumpHyperedges")&&i+1<argc)dumpHyperedges=argv[++i];
    else if(!strcmp(argv[i],"--startLambda")&&i+1<argc){injectedLambda=atof(argv[++i]);hasInjectedLambda=1;if(!isfinite(injectedLambda)||injectedLambda<0)return 2;}
    else if(!strcmp(argv[i],"--network")&&i+1<argc){const char*x=argv[++i];if(!strcmp(x,"sel"))formulation=SEL;else if(!strcmp(x,"hybrid"))formulation=HY;else if(!strcmp(x,"gadget"))formulation=HGV;else return 2;}
    else if(!strcmp(argv[i],"--wide-lcm"))wideLCM=1;
    else if(!strcmp(argv[i],"--approx"))approximate=1;
    else if(!strcmp(argv[i],"--help")){puts("IPC 2.0 hypergraph prototype: --network sel|hybrid|gadget --wide-lcm --approx (Hy mode 6); --accuracy N --dumpVertices FILE --dumpHyperedges FILE --startLambda L");return 0;}
    else {fprintf(stderr,"Unknown option %s\n",argv[i]);return 2;}}
  double start=timer();readGraphFile();double init=timer()-start;start=timer();
  ll css,qs; int iteration=0;
  for(;;){printf("c Iteration %d\nc Computing mincut for lambda = %.12g\n",iteration++,(double)currLambda/APP_VAL/benefitScale);solve();measureS(&css,&qs);
    ll val=checked((__int128)css-(__int128)currLambda*qs);printf("F(lambda) = %.12g\n",(double)val/APP_VAL/benefitScale);
    if(val<0){fputs("Negative max closure value\n",stderr);return 4;}
    if(qs>0 && (__int128)css*bestQS>(__int128)bestCSS*qs)copySourceSet(css,qs);
    if(val==0)break;
    if(qs<=0)return 4;
    currLambda=css/qs+(css%qs!=0);updateCapacities();}
  double elapsed=timer()-start;
  __int128 num=0;ll den=0;int selected=0,reached=0;
  for(int v=0;v<nRight;v++)if(bestSourceSet[nLeft+v]){num-=penalty[v];den+=denom[v];reached++;}
  for(int e=0;e<edgeCount;e++){int all=1;for(int j=incOffset[e];j<incOffset[e+1];j++)if(!bestSourceSet[nLeft+incVertex[j]]){all=0;break;}if(all){num+=benefit[e];selected++;}if(formulation!=HGV&&auxIndex[e]>=0&&all!=bestSourceSet[auxIndex[e]]){fputs("Inconsistent auxiliary set\n",stderr);return 4;}}
  ll nn=checked(num);if(den<=0||nn<0||checked(num*APP_VAL)!=bestCSS||den!=bestQS)return 4;
  double ratio=(double)nn/den/benefitScale;
  printf("c lambda* = %.12g = %lld/(%lld*%lld)\n",ratio,nn,den,benefitScale);
  printf("c selected_hyperedges=%d selected_vertices=%d iterations=%d\n",selected,reached,iteration);
  printf("c init_cpu_s=%.6f ipc_cpu_s=%.6f total_cpu_s=%.6f\n",init,elapsed,init+elapsed);
  printf("s ADSH_RATIO %.12g\n",ratio);
  if(dumpVertices){FILE *f=fopen(dumpVertices,"w");if(!f)return 2;for(int v=0;v<nRight;v++)if(bestSourceSet[nLeft+v])fprintf(f,"%d\n",v+1);fclose(f);}
  if(dumpHyperedges){FILE *f=fopen(dumpHyperedges,"w");if(!f)return 2;for(int e=0;e<edgeCount;e++){int all=1;for(int j=incOffset[e];j<incOffset[e+1];j++)if(!bestSourceSet[nLeft+incVertex[j]]){all=0;break;}if(all)fprintf(f,"%d\n",e+1);}fclose(f);}
  free(nodes);free(arcs);free(oot);free(strongRoots);free(labels);free(labelCount);free(bestSourceSet);free(seedFlag);free(hyperSize);free(incOffset);free(incVertex);free(benefit);free(penalty);free(denom);free(liveVert);free(mkList);free(mkStamp);free(auxIndex);free(sourceArc);free(sinkArc);free(intercept);free(hgvSink);free(liveEdge);
  return 0;
}
